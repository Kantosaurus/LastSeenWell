#include "PrologueDirector.h"

#include "Camera/CameraActor.h"
#include "Components/LightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SceneCapture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "LSWClip.h"
#include "LSWSound.h"
#include "StoryState.h"
#include "LevelSequence.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"
#include "UnrealClient.h"

namespace
{
	constexpr float DropDelay = 0.35f;    // into the slump, the phone leaves her hands
	constexpr float FallTime = 0.45f;     // and reaches the floor
}

APrologueDirector::APrologueDirector()
{
	PrimaryActorTick.bCanEverTick = true;
}

void APrologueDirector::BeginPlay()
{
	Super::BeginPlay();
	if (bStartOnBeginPlay) { Begin(); }
}

void APrologueDirector::Begin()
{
	if (bBegun) { return; }
	bBegun = true;
	Clock = 0.f;
	bAutoPlay = FParse::Param(FCommandLine::Get(), TEXT("PrologueAutoPlay"));
	ACameraActor* View = FParse::Param(FCommandLine::Get(), TEXT("PrologueDebugCam")) && DebugCamera ? DebugCamera.Get() : Camera.Get();
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (PC && View) { PC->SetViewTarget(View); }

	if (DroopSequence)
	{
		FMovieSceneSequencePlaybackSettings Settings;
		Settings.bAutoPlay = false;
		Settings.bPauseAtEnd = true;  // the slump's last pose holds
		ALevelSequenceActor* SequenceActor = nullptr;
		Player = ULevelSequencePlayer::CreateLevelSequencePlayer(this, DroopSequence, Settings, SequenceActor);
		// a stopped player ignores position changes; paused, it evaluates every scrub
		Player->Play();
		Player->Pause();
	}
	TargetDroop = StartingDroop;
	ApplyDroop();

	if (ULightComponent* Light = GetPhoneLight()) { PhoneLightIntensity = Light->Intensity; }

	// the screen is about 340 x 740 in phone space
	GlassTarget = NewObject<UTextureRenderTarget2D>(this);
	GlassTarget->RenderTargetFormat = RTF_RGBA8;
	GlassTarget->InitAutoFormat(512, 1114);
	GlassTarget->UpdateResourceImmediate(true);
	if (GlassCapture)
	{
		USceneCaptureComponent2D* Capture = GlassCapture->GetCaptureComponent2D();
		Capture->TextureTarget = GlassTarget;
		Capture->bCaptureEveryFrame = false;
		Capture->bCaptureOnMovement = false;
		Capture->CaptureSource = SCS_FinalColorLDR;
	}

	FPhoneTiming Timing;
	Timing.StartDelay = StartDelay;
	Timing.TypeInterval = TypeInterval;
	Timing.TypeSlowdown = TypeSlowdown;
	Timing.EllipsisPause = EllipsisPause;
	Timing.SlipCount = SlipCount;
	Timing.MissDelay = MissDelay;
	Timing.SlumpDelay = SlumpDelay;
	Timing.SlumpDuration = SlumpDuration;
	Timing.GlassBrightness = GlassBrightness;

	PhoneWidget = SNew(SPhone).GlassTexture(GlassTarget).Timing(Timing);
	PhoneWidget->OnProgress = [this](float P) { TargetDroop = FMath::Lerp(StartingDroop, 1.f, P); };
	PhoneWidget->OnScreenLight = [this](float Brightness)
	{
		if (ULightComponent* Light = GetPhoneLight()) { Light->SetIntensity(PhoneLightIntensity * Brightness); }
	};
	PhoneWidget->OnSlump = [this] { Slump(); };
	PhoneWidget->OnFloor = [this]
	{
		LSWSound::Play2D(this, TEXT("sfx_phone_drop"), 0.6f);  // the phone, on the tiles
		if (APlayerController* Controller = GetWorld()->GetFirstPlayerController(); Controller && FloorCamera)
		{
			Controller->SetViewTarget(FloorCamera);
		}
	};
	PhoneWidget->OnGlass = [this]
	{
		if (!GlassCapture) { return; }
		// the dark screen reflects whatever is above it: aim at where her head actually ended up
		if (USkeletalMeshComponent* Body = GetBody())
		{
			const FVector Eye = PhoneRest.GetLocation() + FVector(0, 0, GlassEyeHeight);
			GlassCapture->SetActorLocationAndRotation(Eye, (Body->GetSocketLocation(TEXT("head")) - Eye).Rotation());
		}
		GlassCapture->GetCaptureComponent2D()->CaptureScene();
	};

	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(PhoneWidget.ToSharedRef(), 10); }
	if (PC)
	{
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(PhoneWidget);
		PC->SetInputMode(Mode);
		PC->SetShowMouseCursor(false);  // nothing to click: she is doing this, not the player
	}
}

void APrologueDirector::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (PhoneWidget && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(PhoneWidget.ToSharedRef()); }
	PhoneWidget.Reset();
	Super::EndPlay(EndPlayReason);
}

void APrologueDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bBegun) { return; }
	Clock += DeltaSeconds;
	// the phone stays in her hands, whatever pose they are in, until she lets go
	const bool bHeld = !bSlumping || (DropAt >= 0.f && Clock < DropAt);
	if (bHeld) { PlacePhoneInHands(); }
	if (!bSlumping) { ApplyDroop(); }

	if (!bHeld && Phone && DropAt >= 0.f)
	{
		if (!bPhonePlaced)
		{
			bPhonePlaced = true;  // first falling frame: remember where it left her hands
			DropFrom = Phone->GetActorTransform();
		}
		// falls (accelerating) and turns face up onto the tiles
		const float T = FMath::Min((Clock - DropAt) / FallTime, 1.f);
		const float Fall = T * T;
		Phone->SetActorLocationAndRotation(
			FMath::Lerp(DropFrom.GetLocation(), PhoneRest.GetLocation(), Fall),
			FQuat::Slerp(DropFrom.GetRotation(), PhoneRest.GetRotation(), T));
		if (T >= 1.f) { DropAt = -1.f; }
	}
	if (PhoneWidget)
	{
		// audio.md decision 1: the room stays as it is; only the key ticks, spacing out, tell you
		const int32 Typed = PhoneWidget->GetTyped();
		if (Typed != LastTyped) { LSWSound::Play2D(this, TEXT("sfx_tick"), 0.55f, Typed > LastTyped ? 1.f : 0.85f); LastTyped = Typed; }
		const EPhoneStage Stage = PhoneWidget->GetStage();
		if (Stage != LastStage && Stage == EPhoneStage::Sent) { LSWSound::Play2D(this, TEXT("sfx_send"), 0.5f); }
		LastStage = Stage;
	}
	if (bAutoPlay && PhoneWidget) { AutoPlay(DeltaSeconds); }

	// chapter-and-scene-flow.md running order: the prologue's After is Next, The Night Desk
	if (PhoneWidget && !bLeaving && PhoneWidget->GetStage() == EPhoneStage::Title && PhoneWidget->GetStageTime() > TitleHold)
	{
		bLeaving = true;
		if (NextLevel.IsNone()) { FPlatformMisc::RequestExit(false); }
		else { LSWOpenLevel(this, NextLevel); }
	}
}

void APrologueDirector::PlacePhoneInHands()
{
	USkeletalMeshComponent* Body = GetBody();
	if (!Body || !Phone) { return; }
	// between her palms, screen turned up to her face; set every frame from the bones, so it is
	// right as soon as her pose is evaluated and moves with her hands as she starts to go
	const FVector Palms = (Body->GetSocketLocation(TEXT("middle_metacarpal_l")) + Body->GetSocketLocation(TEXT("middle_metacarpal_r"))) / 2;
	const FVector Grip = Palms + FVector(0, 0, PhoneGripLift);
	const FVector ToFace = (Body->GetSocketLocation(TEXT("head")) - Grip).GetSafeNormal();
	Phone->SetActorLocationAndRotation(Grip, (-ToFace).Rotation());  // the phone's -X face is the screen
	if (PhoneLight) { PhoneLight->SetActorLocationAndRotation(Grip + ToFace * 2.f, ToFace.Rotation()); }
}

void APrologueDirector::Slump()
{
	bSlumping = true;
	DropAt = Clock + DropDelay;
	if (!Player) { return; }
	// frames DroopEndFrame..end of the sequence are the slump; play them over SlumpDuration
	const FFrameRate Rate = Player->GetFrameRate();
	const double DroopSeconds = Rate.AsSeconds(FFrameTime(DroopEndFrame));
	const double SlumpSeconds = Player->GetDuration().AsSeconds() - DroopSeconds;
	Player->SetPlaybackPosition(FMovieSceneSequencePlaybackParams(FFrameTime(DroopEndFrame), EUpdatePositionMethod::Jump));
	Player->SetPlayRate(SlumpSeconds > 0.0 ? float(SlumpSeconds / SlumpDuration) : 1.f);
	Player->Play();
}

void APrologueDirector::ApplyDroop()
{
	// ease toward the typed amount so each letter slides her cheek a little further
	const float Next = Droop < 0.f ? TargetDroop : FMath::FInterpTo(Droop, TargetDroop, GetWorld()->GetDeltaSeconds(), 2.5f);
	if (!Player || FMath::IsNearlyEqual(Next, Droop, 1e-4f)) { return; }
	Droop = Next;
	const double DroopSeconds = Player->GetFrameRate().AsSeconds(FFrameTime(DroopEndFrame));
	Player->SetPlaybackPosition(FMovieSceneSequencePlaybackParams(float(Droop * DroopSeconds * 0.999), EUpdatePositionMethod::Scrub));
}

void APrologueDirector::AutoPlay(float)
{
	const EPhoneStage Stage = PhoneWidget->GetStage();
	const float T = PhoneWidget->GetStageTime();
	if (Stage == EPhoneStage::Typing && Clock > 1.5f) { Shot(TEXT("01_open")); }
	if (PhoneWidget->GetTyped() >= 30) { Shot(TEXT("02_halfway")); }
	if (Stage == EPhoneStage::Suggest && T > 0.5f) { Shot(TEXT("03_ill")); }
	if (Stage == EPhoneStage::Suggest && T > MissDelay + 0.15f) { Shot(TEXT("04_mistap")); }
	if (Stage == EPhoneStage::Sent && T > 1.2f) { Shot(TEXT("05_sent")); }
	if (Stage == EPhoneStage::Slump && T > SlumpDuration * 0.5f) { Shot(TEXT("05b_slump")); }
	if (Stage == EPhoneStage::Dimming && T > 0.5f) { Shot(TEXT("05c_floor")); }
	if (Stage == EPhoneStage::Glass && T > 2.f) { Shot(TEXT("06_glass")); }
	if (Stage == EPhoneStage::Title && T > 6.f) { Shot(TEXT("07_title")); }
}

void APrologueDirector::Shot(const FString& Name)
{
	if (ShotsTaken.Contains(Name)) { return; }
	ShotsTaken.Add(Name);
	LSWClip::Shot(Name);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoShots"))) { return; }  // a recorded run: no screenshot hitches, no stolen clip frame
	FScreenshotRequest::RequestScreenshot(Name, true, false);
}

USkeletalMeshComponent* APrologueDirector::GetBody() const
{
	if (!Mum) { return nullptr; }
	TArray<USkeletalMeshComponent*> Meshes;
	Mum->GetComponents(Meshes);
	for (USkeletalMeshComponent* Mesh : Meshes)
	{
		if (Mesh->GetName() == TEXT("Body")) { return Mesh; }
	}
	return nullptr;
}

ULightComponent* APrologueDirector::GetPhoneLight() const
{
	return PhoneLight ? PhoneLight->FindComponentByClass<ULightComponent>() : nullptr;
}
