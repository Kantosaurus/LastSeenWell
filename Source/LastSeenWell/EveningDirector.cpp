#include "EveningDirector.h"

#include "AmbientCat.h"
#include "Camera/PlayerCameraManager.h"
#include "EngineUtils.h"
#include "EveningCharacter.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Interactable.h"
#include "LSWClip.h"
#include "PrologueDirector.h"
#include "Sound/AmbientSound.h"
#include "StoryState.h"
#include "TimerManager.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogEvening, Log, All);

AEveningDirector::AEveningDirector()
{
	PrimaryActorTick.bCanEverTick = true;
}

void AEveningDirector::BeginPlay()
{
	Super::BeginPlay();
	bAutoPlay = FParse::Param(FCommandLine::Get(), TEXT("PrologueAutoPlay"));
	// hidden actors still collide: the posed Mum sits exactly where she walks to the bath
	for (AActor* A : HiddenUntilStroke) { if (A) { A->SetActorHiddenInGame(true); A->SetActorEnableCollision(false); } }
	for (TActorIterator<AInteractable> It(GetWorld()); It; ++It) { It->OnUsed.AddUObject(this, &AEveningDirector::OnUsed); }
	if (Bus) { BusFrom = Bus->GetActorLocation(); }
	if (Cat && Player) { Cat->Watch = Player; }
	if (UStoryState* Story = UStoryState::Of(this)) { Story->SaveAt(TEXT("Prologue"), TEXT("Prologue · 21:52")); }
	if (FlatSound) { FlatSound->Stop(); }

	if (FParse::Param(FCommandLine::Get(), TEXT("PrologueOnly")) || !Player)
	{
		HandOffToStroke(false);
		return;
	}
	// the opening: out of black at the bus stop as the bus pulls away; hers once it has cleared
	Player->SetPlayable(false);
	Fade(1.f, 0.f, OpeningIn);
	After(OpeningIn * 0.6f, [this] { if (!bStroke) { Player->SetPlayable(true); } });
}

void AEveningDirector::Fade(float From, float To, float Seconds)
{
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(From, To, Seconds, FLinearColor::Black, false, true);
	}
}

void AEveningDirector::After(float Seconds, TFunction<void()> Then)
{
	FTimerHandle Handle;
	GetWorldTimerManager().SetTimer(Handle, FTimerDelegate::CreateLambda(MoveTemp(Then)), FMath::Max(Seconds, 0.01f), false);
}

void AEveningDirector::OnUsed(AInteractable* Used)
{
	if (!Used->Fact.IsNone())
	{
		Facts.Add(Used->Fact);
		UE_LOG(LogEvening, Display, TEXT("fact %s"), *Used->Fact.ToString());
	}
	if (Used == CatBowl && Cat) { Cat->Feed(); }
	if (Used == Sit) { HandOffToStroke(true); }
}

void AEveningDirector::CurtainHome()
{
	// chapter-and-scene-flow.md: location changes only under a curtain cut
	bHome = true;
	Player->SetPlayable(false);
	Fade(0.f, 1.f, CurtainOut);
	After(CurtainOut + 0.2f, [this]
	{
		if (!FlatStart) { return; }
		Player->CameraArm->bEnableCameraLag = false;  // no swoop across town in the dark
		if (StreetSound) { StreetSound->Stop(); }
		if (FlatSound) { FlatSound->Play(); }
		Player->SetActorLocationAndRotation(FlatStart->GetActorLocation(), FRotator(0, FlatStart->GetActorRotation().Yaw, 0), false, nullptr, ETeleportType::TeleportPhysics);
		if (AController* C = Player->GetController()) { C->SetControlRotation(FRotator(-10, FlatStart->GetActorRotation().Yaw, 0)); }
		Fade(1.f, 0.f, CurtainIn);
		After(0.2f, [this] { Player->CameraArm->bEnableCameraLag = true; });
		After(CurtainIn * 0.5f, [this] { if (!bStroke) { Player->SetPlayable(true); } });
	});
}

void AEveningDirector::HandOffToStroke(bool bFade)
{
	if (bStroke) { return; }
	bStroke = true;
	if (Player) { Player->SetPlayable(false); }
	auto Swap = [this, bFade]
	{
		// she sat down; the posed Mum (keyed in LS_Droop) is her from here
		if (Player) { Player->SetBodyHidden(true); }
		for (AActor* A : HiddenUntilStroke) { if (A) { A->SetActorHiddenInGame(false); } }
		for (AActor* A : HiddenAtStroke) { if (A) { A->SetActorHiddenInGame(true); } }
		if (BathroomDoor) { BathroomDoor->SetActorTransform(DoorClosed); }
		UE_LOG(LogEvening, Display, TEXT("stroke begins; facts: %d"), Facts.Num());
		if (Stroke) { Stroke->Begin(); }
		if (bFade) { Fade(1.f, 0.f, CutIn); }
	};
	if (bFade)
	{
		Fade(0.f, 1.f, CutOut);
		After(CutOut + 0.1f, Swap);
	}
	else
	{
		Swap();
	}
}

void AEveningDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;
	if (Bus)
	{
		const float T = FMath::Clamp((Clock - 0.5f) / 8.f, 0.f, 1.f);
		Bus->SetActorLocation(BusFrom + BusDrive * T * T);  // pulls away, gathering speed
	}
	if (!bHome && !bStroke && Player && StreetExit && FVector::Dist2D(Player->GetActorLocation(), StreetExit->GetActorLocation()) < ExitRadius)
	{
		CurtainHome();
	}
	if (Player) { Player->SetGoal(NextGoal(), GoalText); }
	if (bAutoPlay) { AutoPlay(DeltaSeconds); }
}

AActor* AEveningDirector::NextGoal()
{
	// the waypoint follows the self-play order: the first thing not yet used that can be (home: nothing back on the street)
	if (bStroke) { return nullptr; }
	int32 Start = 0;
	for (int32 I = 0; bHome && I < AutoSteps.Num(); ++I) { if (AutoSteps[I].Target == StreetExit) { Start = I + 1; } }
	for (int32 I = Start; I < AutoSteps.Num(); ++I)
	{
		const FEveningAutoStep& S = AutoSteps[I];
		if (S.Target && S.Target == StreetExit)
		{
			if (!bHome) { GoalText = NSLOCTEXT("Evening", "WalkHome", "Walk home"); return StreetExit; }
			continue;
		}
		AInteractable* It = Cast<AInteractable>(S.Target);
		if (S.bUse && It && !It->WasUsed() && It->IsUsable()) { GoalText = It->Verb; return It; }
	}
	return nullptr;
}

void AEveningDirector::Shot(const FString& Name)
{
	if (Name.IsEmpty() || ShotsTaken.Contains(Name)) { return; }
	ShotsTaken.Add(Name);
	LSWClip::Shot(Name);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoShots"))) { return; }  // a recorded run: no screenshot hitches, no stolen clip frame
	FScreenshotRequest::RequestScreenshot(Name, true, false);
}

void AEveningDirector::AutoPlay(float DeltaSeconds)
{
	if (Clock > OpeningIn + 0.6f) { Shot(TEXT("e00_open")); }
	if (bStroke || !Player || !AutoSteps.IsValidIndex(Step)) { return; }
	if (Player->GetModes().GetMode() == EInputMode::Watch) { Player->SetAutopilotMove(FVector::ZeroVector); return; }  // a cut is running
	const FEveningAutoStep& S = AutoSteps[Step];
	StepClock += DeltaSeconds;
	auto Next = [this] { ++Step; Via = 0; StepClock = 0.f; AutoState = EAuto::Walk; };

	switch (AutoState)
	{
	case EAuto::Walk:
	{
		if (!S.Target || (S.Target == StreetExit && bHome)) { Next(); return; }  // the cut already took her home
		const bool bVia = S.Via.IsValidIndex(Via);
		const FVector Point = bVia ? S.Via[Via] : S.Target->GetActorLocation();
		const FVector To = Point - Player->GetActorLocation();
		if (To.Size2D() <= (bVia ? 25.f : S.StopDistance))
		{
			if (bVia) { ++Via; return; }
			Player->SetAutopilotMove(FVector::ZeroVector);
			AutoState = EAuto::Settle;
			StepClock = 0.f;
			return;
		}
		Player->SetAutopilotMove(To);
		if (StepClock > 40.f)
		{
			UE_LOG(LogEvening, Warning, TEXT("autoplay: step %d never reached %s; she is at %s heading for %s (via %d)"), Step,
				*S.Target->GetActorNameOrLabel(), *Player->GetActorLocation().ToCompactString(), *Point.ToCompactString(), Via);
			Shot(FString::Printf(TEXT("stuck_%d"), Step));
			Player->SetAutopilotMove(FVector::ZeroVector);
			Next();
		}
		return;
	}
	case EAuto::Settle:
		if (S.Target)
		{
			const FVector To = (S.Target->GetActorLocation() - Player->GetActorLocation()).GetSafeNormal2D();
			Player->SetActorRotation(FMath::RInterpTo(Player->GetActorRotation(), To.Rotation(), DeltaSeconds, 6.f));
			if (AController* C = Player->GetController())  // the camera looks where she looks, for the shot
			{
				C->SetControlRotation(FMath::RInterpTo(C->GetControlRotation(), FRotator(-10, To.Rotation().Yaw, 0), DeltaSeconds, 4.f));
			}
		}
		if (StepClock < 1.0f) { return; }  // turn, let the prompt appear
		Shot(S.Shot);
		if (S.bUse)
		{
			if (Player->GetFocus() != S.Target)
			{
				UE_LOG(LogEvening, Warning, TEXT("autoplay: step %d focus is %s, not %s"), Step,
					Player->GetFocus() ? *Player->GetFocus()->GetActorNameOrLabel() : TEXT("nothing"), *S.Target->GetActorNameOrLabel());
			}
			Player->PressUse();
			AutoState = Player->IsHolding() ? EAuto::Holding : EAuto::Wait;
		}
		else
		{
			AutoState = EAuto::Wait;
		}
		StepClock = 0.f;
		return;
	case EAuto::Holding:
		if (!Player->IsHolding()) { AutoState = EAuto::Wait; StepClock = 0.f; }
		return;
	case EAuto::Wait:
		if (StepClock >= S.WaitAfter) { Next(); }
		return;
	}
}
