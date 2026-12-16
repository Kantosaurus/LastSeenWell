#include "EveningCharacter.h"
#include "Options.h"

#include "Materials/MaterialInterface.h"

#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/BlendSpace.h"
#include "Camera/CameraComponent.h"
#include "ChapterUI.h"
#include "Components/CapsuleComponent.h"
#include "Components/ChildActorComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Interactable.h"
#include "LSWBodyAnim.h"
#include "LSWSound.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SLeafWidget.h"

/** The context prompt: a small key and the verb, anchored to the object (exploration-and-interaction.md). */
class SPrompt : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SPrompt) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) { SetVisibility(EVisibility::HitTestInvisible); }

	FVector2D ScreenPos = FVector2D::ZeroVector;  // in viewport pixels
	FText Verb;
	float Alpha = 0.f;
	float Progress = -1.f;  // < 0: not a hold in progress
	FText Aside;            // what she notices about a thing she looked at
	float AsideAlpha = 0.f;
	// the waypoint: where the story wants her next, and the objective in words (top left)
	FText Goal;
	float GoalAlpha = 0.f;       // the objective line
	float MarkAlpha = 0.f;       // the marker (fades out up close, where the prompt takes over)
	FVector2D GoalPos = FVector2D::ZeroVector;  // in viewport pixels
	FVector2D GoalDir = FVector2D(0, 1);        // off screen: the way to turn, on screen axes
	bool bGoalEdge = false;
	float GoalMetres = 0.f;

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		using namespace LSW;
		const float Scale = Geo.GetLocalSize().Y / 1080.f;
		if (AsideAlpha > 0.01f && !Aside.IsEmpty())
		{
			// what she notices: an oblique line over the scene, where the subtitles sit
			const FSlateFontInfo F = Type(22 * Scale, TEXT("Oblique"));
			const FVector2D Size = LSW::Measure(Aside, F);
			Lit(Out, Layer + 1, Geo, FVector2D((Geo.GetLocalSize().X - Size.X) / 2, Geo.GetLocalSize().Y - 120 * Scale), Aside, F, FLinearColor(Paper.R, Paper.G, Paper.B, 0.9f * AsideAlpha));
		}
		if (GoalAlpha > 0.01f && !Goal.IsEmpty())
		{
			// the objective: a short rule and the verb in spaced capitals, top left
			const FLinearColor Ink(Paper.R, Paper.G, Paper.B, 0.9f * GoalAlpha), Warm(0.93f, 0.82f, 0.66f, 0.95f * GoalAlpha);
			const FVector2D At(64 * Scale, 56 * Scale);
			const FText Words = Caps(Goal);
			const FSlateFontInfo F = Type(16 * Scale, TEXT("Medium"), 260);
			const FVector2D Size = LSW::Measure(Words, F);
			// a soft dark plate under it, so it reads on a pale wall as well as at night
			FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(FVector2f(Size.X + 52 * Scale, Size.Y + 20 * Scale), FSlateLayoutTransform(FVector2f(At - FVector2D(14, 10) * Scale))),
				&ShadeBrush, ESlateDrawEffect::None, FLinearColor(0, 0, 0, 0.45f * GoalAlpha));
			Rule(Out, Layer + 1, Geo, At + FVector2D(0, Size.Y / 2 - 0.75f * Scale), 18 * Scale, 1.5f * Scale, Warm);
			Lit(Out, Layer + 1, Geo, At + FVector2D(28 * Scale, 0), Words, F, Ink);
		}
		if (MarkAlpha > 0.01f)
		{
			const FLinearColor Warm(0.93f, 0.82f, 0.66f, 0.95f * MarkAlpha);
			const FVector2D P = GoalPos / Geo.Scale;
			const float R = 9.f * Scale;
			auto Line = [&](TArray<FVector2f> Pts, float W) { FSlateDrawElement::MakeLines(Out, Layer + 1, Geo.ToPaintGeometry(), Pts, ESlateDrawEffect::None, Warm, true, W); };
			if (bGoalEdge)
			{
				// at the screen's edge, a chevron pointing the way
				const FVector2D D = GoalDir.GetSafeNormal(), N(-D.Y, D.X);
				Line({FVector2f(P - D * R + N * R), FVector2f(P + D * R), FVector2f(P - D * R - N * R)}, 2.f * Scale);
			}
			else
			{
				// over the thing: a hairline diamond with a dot, and how far
				Line({FVector2f(P + FVector2D(0, -R)), FVector2f(P + FVector2D(R, 0)), FVector2f(P + FVector2D(0, R)), FVector2f(P + FVector2D(-R, 0)), FVector2f(P + FVector2D(0, -R))}, 1.5f * Scale);
				FSlateDrawElement::MakeBox(Out, Layer + 1, Geo.ToPaintGeometry(FVector2f(4 * Scale, 4 * Scale), FSlateLayoutTransform(FVector2f(P - FVector2D(2 * Scale, 2 * Scale)))), &ShadeBrush, ESlateDrawEffect::None, Warm);
				const FText M = FText::FromString(FString::Printf(TEXT("%d m"), FMath::Max(1, FMath::RoundToInt(GoalMetres))));
				const FSlateFontInfo F = Type(12 * Scale, TEXT("Medium"), 120);
				Lit(Out, Layer + 1, Geo, P + FVector2D(-LSW::Measure(M, F).X / 2, R + 6 * Scale), M, F, Warm);
			}
		}
		if (Alpha <= 0.01f || Verb.IsEmpty()) { return Layer + 3; }
		// the prompt: a hairline key and the verb in small spaced capitals
		const FSlateFontInfo Font = LabelFont(Scale);
		const FSlateFontInfo KeyFont = Type(11 * Scale, TEXT("Medium"));
		const FText Word = Caps(Verb);
		const FVector2D TextSize = LSW::Measure(Word, Font);
		const float Key = 21.f * Scale, Gap = 10.f * Scale;
		const FVector2D Local = ScreenPos / Geo.Scale;  // viewport pixels → this widget's units
		const FVector2D Origin = Local - FVector2D((Key + Gap + TextSize.X) / 2, Key / 2);

		const FLinearColor Ink(Paper.R, Paper.G, Paper.B, 0.95f * Alpha);
		// the key: a hairline square with its letter, over a faint dark fill so it reads on pale walls.
		// A rounded box fills with the draw tint and outlines in the brush's colour, untinted, so the outline fades here.
		KeyLine.OutlineSettings.Color = Ink;
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(FVector2f(Key, Key), FSlateLayoutTransform(FVector2f(Origin))),
			&KeyLine, ESlateDrawEffect::None, FLinearColor(0, 0, 0, 0.35f * Alpha));
		const FText E = FText::FromString(TEXT("E"));
		const FVector2D EM = LSW::Measure(E, KeyFont);
		LSW::Text(Out, Layer + 2, Geo, Origin + (FVector2D(Key, Key) - EM) / 2, E, KeyFont, Ink);
		Lit(Out, Layer + 1, Geo, Origin + FVector2D(Key + Gap, (Key - TextSize.Y) / 2), Word, Font, Ink);
		if (Progress >= 0.f)
		{
			// the hold, as a thin line under the verb (the object itself is the main feedback)
			FSlateDrawElement::MakeBox(Out, Layer + 2, Geo.ToPaintGeometry(FVector2f(TextSize.X * Progress, 1.5f * Scale),
				FSlateLayoutTransform(FVector2f(Origin + FVector2D(Key + Gap, Key + 2 * Scale)))), &ShadeBrush, ESlateDrawEffect::None, Ink);
		}
		return Layer + 3;
	}

private:
	mutable FSlateRoundedBoxBrush KeyLine{FLinearColor::White, 3.f, FLinearColor::White, 1.f};
	FSlateRoundedBoxBrush ShadeBrush{FLinearColor::White, 8.f};
};

AEveningCharacter::AEveningCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(28.f, 86.f);

	bUseControllerRotationYaw = false;
	bUseControllerRotationPitch = false;
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->bOrientRotationToMovement = true;
	Move->RotationRate = FRotator(0, 300, 0);
	Move->MaxWalkSpeed = WalkSpeed;
	Move->MaxAcceleration = 600.f;
	Move->BrakingDecelerationWalking = 500.f;
	Move->MaxStepHeight = 20.f;
	Move->NavAgentProps.bCanJump = false;

	CameraArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraArm"));
	CameraArm->SetupAttachment(RootComponent);
	CameraArm->SetRelativeLocation(FVector(0, 0, 62));  // about her shoulders
	CameraArm->TargetArmLength = 190.f;
	CameraArm->SocketOffset = FVector(0, 38, 4);       // over her right shoulder
	CameraArm->bUsePawnControlRotation = true;
	CameraArm->ProbeSize = 10.f;
	CameraArm->bEnableCameraLag = true;
	CameraArm->CameraLagSpeed = 8.f;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraArm, USpringArmComponent::SocketName);
	FollowCamera->FieldOfView = 70.f;

	MetaHuman = CreateDefaultSubobject<UChildActorComponent>(TEXT("MetaHuman"));
	MetaHuman->SetupAttachment(RootComponent);
	MetaHuman->SetRelativeLocation(FVector(0, 0, -86));
	MetaHuman->SetRelativeRotation(FRotator(0, -90, 0));  // MetaHuman meshes face +Y
}

void AEveningCharacter::BeginPlay()
{
	if (MetaHumanClass && MetaHuman->GetChildActorClass() != MetaHumanClass) { MetaHuman->SetChildActorClass(MetaHumanClass); }
	Super::BeginPlay();
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
	Prompt = SNew(SPrompt);
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Prompt.ToSharedRef(), 5); }
}

void AEveningCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Prompt && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Prompt.ToSharedRef()); }
	Prompt.Reset();
	Super::EndPlay(EndPlayReason);
}

void AEveningCharacter::EnsureInput()
{
	if (Mapping) { return; }
	auto MakeAction = [this](EInputActionValueType Type)
	{
		UInputAction* A = NewObject<UInputAction>(this);
		A->ValueType = Type;
		return A;
	};
	MoveAction = MakeAction(EInputActionValueType::Axis2D);
	MouseLookAction = MakeAction(EInputActionValueType::Axis2D);
	StickLookAction = MakeAction(EInputActionValueType::Axis2D);
	UseAction = MakeAction(EInputActionValueType::Boolean);
	BackAction = MakeAction(EInputActionValueType::Boolean);

	Mapping = NewObject<UInputMappingContext>(this);
	auto Swizzle = [this] { UInputModifierSwizzleAxis* M = NewObject<UInputModifierSwizzleAxis>(this); M->Order = EInputAxisSwizzle::YXZ; return M; };
	auto Negate = [this](bool X, bool Y) { UInputModifierNegate* M = NewObject<UInputModifierNegate>(this); M->bX = X; M->bY = Y; M->bZ = false; return M; };
	auto DeadZone = [this](float Lower) { UInputModifierDeadZone* M = NewObject<UInputModifierDeadZone>(this); M->LowerThreshold = Lower; M->Type = EDeadZoneType::Radial; return M; };

	// input.md Rule 1: W A S D / left stick move; mouse / right stick look; E, left mouse, pad A use; Q, right mouse, pad B back
	Mapping->MapKey(MoveAction, EKeys::D);
	Mapping->MapKey(MoveAction, EKeys::A).Modifiers.Add(Negate(true, false));
	Mapping->MapKey(MoveAction, EKeys::W).Modifiers.Add(Swizzle());
	FEnhancedActionKeyMapping& S = Mapping->MapKey(MoveAction, EKeys::S);
	S.Modifiers.Add(Swizzle());
	S.Modifiers.Add(Negate(true, true));
	Mapping->MapKey(MoveAction, EKeys::Gamepad_Left2D).Modifiers.Add(DeadZone(0.15f));
	Mapping->MapKey(MouseLookAction, EKeys::Mouse2D);
	Mapping->MapKey(StickLookAction, EKeys::Gamepad_Right2D).Modifiers.Add(DeadZone(0.20f));
	for (const FKey& K : {EKeys::E, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Bottom}) { Mapping->MapKey(UseAction, K); }
	for (const FKey& K : {EKeys::Q, EKeys::RightMouseButton, EKeys::Gamepad_FaceButton_Right}) { Mapping->MapKey(BackAction, K); }
}

void AEveningCharacter::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();
	EnsureInput();
	if (const APlayerController* PC = Cast<APlayerController>(Controller))
	{
		if (UEnhancedInputLocalPlayerSubsystem* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
		{
			Sub->AddMappingContext(Mapping, 0);
		}
	}
}

void AEveningCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	EnsureInput();
	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		EIC->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AEveningCharacter::Move);
		EIC->BindAction(MouseLookAction, ETriggerEvent::Triggered, this, &AEveningCharacter::MouseLook);
		EIC->BindAction(StickLookAction, ETriggerEvent::Triggered, this, &AEveningCharacter::StickLook);
		EIC->BindAction(UseAction, ETriggerEvent::Started, this, &AEveningCharacter::OnUsePressed);
		EIC->BindAction(UseAction, ETriggerEvent::Completed, this, &AEveningCharacter::OnUseReleased);
		EIC->BindAction(BackAction, ETriggerEvent::Started, this, &AEveningCharacter::OnBack);
	}
}

void AEveningCharacter::Move(const FInputActionValue& Value)
{
	if (!Modes.AllowsMoveAndLook() || !Controller) { return; }
	const FVector2D V = Value.Get<FVector2D>().GetClampedToMaxSize(1.f);
	const FRotator Yaw(0, Controller->GetControlRotation().Yaw, 0);
	AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::X), V.Y);
	AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y), V.X);
}

void AEveningCharacter::MouseLook(const FInputActionValue& Value)
{
	const FVector2D Counts = Value.Get<FVector2D>();
	const float K = MouseSensitivity * LSWOptions::MouseScale();  // the Options "Mouse" slider
	AddLook(Counts.X * K, Counts.Y * K);  // input.md Formula 1
}

void AEveningCharacter::StickLook(const FInputActionValue& Value)
{
	const FVector2D V = Value.Get<FVector2D>();
	const float Mag = FMath::Min(V.Size(), 1.f);
	if (Mag <= 0.f) { return; }
	const FVector2D Look = V / V.Size() * FMath::Square(Mag) * StickLookRate * FMath::Min(GetWorld()->GetDeltaSeconds(), 0.1f);  // Formula 2
	AddLook(Look.X, Look.Y);
}

void AEveningCharacter::AddLook(float Yaw, float Pitch)
{
	if (!Modes.AllowsMoveAndLook() || !Controller) { return; }
	FRotator R = Controller->GetControlRotation();
	R.Yaw = FRotator::NormalizeAxis(R.Yaw + Yaw);
	R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch + Pitch), PitchMin, PitchMax);  // camera.md look_accumulate
	Controller->SetControlRotation(R);
}

void AEveningCharacter::PressUse()
{
	if (!Modes.AllowsUse() || HoldTarget.IsValid()) { return; }
	AInteractable* Target = Focus.Get();
	if (!Target || !Target->IsUsable()) { return; }
	if (Target->HoldTime <= 0.f)
	{
		if (!Target->ExamineLine.IsEmpty() && Prompt) { Prompt->Aside = Target->ExamineLine; AsideClock = 0.f; }
		Target->Use();  // an Act: done on press
		Focus.Reset();
		FocusTime = 0.f;
		return;
	}
	Hold.Press(GetWorld()->GetRealTimeSeconds());
	HoldTarget = Target;
	Modes.Request(EInputMode::Hands, EModeRequester::SmallHands);
	GetCharacterMovement()->StopMovementImmediately();
}

void AEveningCharacter::ReleaseUse()
{
	if (HoldTarget.IsValid()) { CancelHold(); }  // released before the verb finished
}

void AEveningCharacter::OnBack(const FInputActionValue&)
{
	if (HoldTarget.IsValid()) { CancelHold(); }
}

void AEveningCharacter::CancelHold()
{
	Hold.Cancel(GetWorld()->GetRealTimeSeconds());
	if (AInteractable* T = HoldTarget.Get()) { T->SetHoldProgress(0.f); }
	HoldTarget.Reset();
	Modes.Request(EInputMode::Explore, EModeRequester::SmallHands);
}

void AEveningCharacter::UpdateHold()
{
	AInteractable* T = HoldTarget.Get();
	if (!T) { return; }
	const double Now = GetWorld()->GetRealTimeSeconds();
	// small-hands hold_progress = clamp(D / VerbHoldTime, 0, 1), D counted from key-down
	const float D = Hold.IsDown() ? FMath::Max(Hold.Held(Now), 0.f) : 0.f;
	const float Progress = FMath::Clamp(D / T->HoldTime, 0.f, 1.f);
	T->SetHoldProgress(Progress);
	if (Progress >= 1.f)
	{
		Hold.Release(Now);
		HoldTarget.Reset();
		T->Use();
		Focus.Reset();
		FocusTime = 0.f;
		Modes.Request(EInputMode::Explore, EModeRequester::SmallHands);
	}
}

void AEveningCharacter::UpdateFocus(float DeltaSeconds)
{
	if (HoldTarget.IsValid()) { return; }  // focus stays on what her hands are doing
	AInteractable* Best = nullptr;
	float BestScore = TNumericLimits<float>::Max();
	const FVector Here = GetActorLocation();
	const FVector Facing = GetActorForwardVector().GetSafeNormal2D();
	const float CosLimit = FMath::Cos(FMath::DegreesToRadians(FacingHalfAngle));
	if (Modes.GetMode() == EInputMode::Explore)
	{
		for (TActorIterator<AInteractable> It(GetWorld()); It; ++It)
		{
			AInteractable* I = *It;
			if (!I->IsUsable() || I->IsHidden()) { continue; }
			const FVector To = I->GetPromptLocation() - Here;
			const float Radius = I->UseRadiusOverride > 0.f ? I->UseRadiusOverride : UseRadius;
			const float Dist = To.Size2D();
			if (Dist > Radius || FMath::Abs(To.Z) > 180.f) { continue; }
			const float Cos = Dist < 1.f ? 1.f : FVector::DotProduct(Facing, To.GetSafeNormal2D());
			if (Cos < CosLimit) { continue; }
			const float Score = Dist * (2.f - Cos) * (I == Preferred.Get() ? 0.1f : 1.f);
			if (Score < BestScore) { BestScore = Score; Best = I; }
		}
	}
	if (Best != Focus.Get()) { Focus = Best; FocusTime = 0.f; }
	else if (Best) { FocusTime += DeltaSeconds; }
}

USkeletalMeshComponent* AEveningCharacter::GetBody() const
{
	AActor* Child = MetaHuman ? MetaHuman->GetChildActor() : nullptr;
	if (!Child) { return nullptr; }
	TArray<USkeletalMeshComponent*> Meshes;
	Child->GetComponents(Meshes);
	for (USkeletalMeshComponent* M : Meshes) { if (M->GetName() == TEXT("Body")) { return M; } }
	return nullptr;
}

void AEveningCharacter::UpdateLocomotion()
{
	USkeletalMeshComponent* Body = GetBody();
	if (!Body || !Locomotion) { return; }
	if (!bLocomotionStarted)
	{
		Body->PlayAnimation(Locomotion, true);
		bLocomotionStarted = true;
	}
	StepLength = LSWDriveWalk(Body, GetVelocity().Size2D());
}

void AEveningCharacter::UpdatePrompt()
{
	if (!Prompt) { return; }
	if (AsideClock >= 0.f)
	{
		AsideClock += GetWorld()->GetDeltaSeconds();
		const float Shown = FMath::Clamp(1.5f + 0.06f * Prompt->Aside.ToString().Len(), 2.5f, 8.f);  // read at an easy pace
		Prompt->AsideAlpha = FMath::Clamp(FMath::Min(AsideClock * 4.f, (Shown - AsideClock) * 2.f), 0.f, 1.f);
		if (AsideClock > Shown) { AsideClock = -1.f; Prompt->AsideAlpha = 0.f; }
	}
	UpdateGoal();
	AInteractable* T = HoldTarget.IsValid() ? HoldTarget.Get() : Focus.Get();
	const bool bShow = T && (HoldTarget.IsValid() || FocusTime >= PromptDelay) && !bBodyHidden;
	Prompt->Alpha = FMath::FInterpTo(Prompt->Alpha, bShow ? 1.f : 0.f, GetWorld()->GetDeltaSeconds(), 8.f);
	if (!T) { return; }
	FVector2D Screen;
	if (APlayerController* PC = Cast<APlayerController>(Controller); PC && PC->ProjectWorldLocationToScreen(T->GetPromptLocation(), Screen))
	{
		Prompt->ScreenPos = Screen;
		Prompt->Verb = T->Verb;
		Prompt->Progress = HoldTarget.IsValid() ? FMath::Clamp(FMath::Max(Hold.Held(GetWorld()->GetRealTimeSeconds()), 0.f) / T->HoldTime, 0.f, 1.f) : -1.f;
	}
}

void AEveningCharacter::SetGoal(AActor* Target, const FText& Text)
{
	GoalTarget = Target;
	if (Prompt && Target) { Prompt->Goal = Text; }
}

void AEveningCharacter::UpdateGoal()
{
	const float Dt = GetWorld()->GetDeltaSeconds();
	APlayerController* PC = Cast<APlayerController>(Controller);
	AActor* G = GoalTarget.Get();
	const bool bLive = G && PC && Modes.AllowsMoveAndLook() && !bBodyHidden && !FParse::Param(FCommandLine::Get(), TEXT("NoWaypoint"));
	Prompt->GoalAlpha = FMath::FInterpTo(Prompt->GoalAlpha, bLive ? 1.f : 0.f, Dt, 4.f);
	float Mark = 0.f;
	if (bLive)
	{
		const AInteractable* I = Cast<AInteractable>(G);
		const FVector World = I ? I->GetPromptLocation() + FVector(0, 0, 25) : G->GetActorLocation() + FVector(0, 0, 100);
		const float Dist = FVector::Dist(World, GetActorLocation());
		Prompt->GoalMetres = Dist / 100.f;
		// up close the use prompt says it all; the marker fades between 3 m and 1.5 m
		Mark = Focus.Get() == G ? 0.f : FMath::Clamp((Dist - 150.f) / 150.f, 0.f, 1.f);
		int32 VX = 0, VY = 0;
		PC->GetViewportSize(VX, VY);
		FVector CamLoc;
		FRotator CamRot;
		PC->GetPlayerViewPoint(CamLoc, CamRot);
		const FVector L = CamRot.UnrotateVector(World - CamLoc);  // X ahead, Y right, Z up
		const FVector2D Half(VX / 2.f, VY / 2.f), Inset(Half.X - 70.f * VY / 1080.f, Half.Y - 70.f * VY / 1080.f);
		FVector2D Screen;
		const bool bOn = L.X > 10.f && PC->ProjectWorldLocationToScreen(World, Screen)
			&& FMath::Abs(Screen.X - Half.X) < Inset.X && FMath::Abs(Screen.Y - Half.Y) < Inset.Y;
		Prompt->bGoalEdge = !bOn;
		if (bOn) { Prompt->GoalPos = Screen; }
		else
		{
			// pin a chevron to the edge, in the direction to turn (straight behind: down)
			FVector2D D(L.Y, -L.Z);
			if (L.X < 0.f && D.Size() < 0.2f * FMath::Abs(L.X)) { D = FVector2D(0, 1); }
			D = D.GetSafeNormal();
			const float K = FMath::Min(Inset.X / FMath::Max(FMath::Abs(D.X), 1e-3f), Inset.Y / FMath::Max(FMath::Abs(D.Y), 1e-3f));
			Prompt->GoalPos = Half + D * K;
			Prompt->GoalDir = D;
			Mark = FMath::Max(Mark, 0.6f);
		}
	}
	Prompt->MarkAlpha = FMath::FInterpTo(Prompt->MarkAlpha, Mark, Dt, 6.f);
}

void AEveningCharacter::SetPlayable(bool bPlayable)
{
	if (HoldTarget.IsValid()) { CancelHold(); }
	Modes.Request(bPlayable ? EInputMode::Explore : EInputMode::Watch, EModeRequester::ScriptedSequences);
	if (!bPlayable)
	{
		GetCharacterMovement()->StopMovementImmediately();
		Focus.Reset();
	}
}

void AEveningCharacter::SetBodyHidden(bool bHide)
{
	bBodyHidden = bHide;
	if (AActor* Child = MetaHuman->GetChildActor()) { Child->SetActorHiddenInGame(bHide); }
}

void AEveningCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!AutopilotMove.IsNearlyZero() && Modes.AllowsMoveAndLook()) { AddMovementInput(AutopilotMove.GetSafeNormal2D(), 1.f); }
	UpdateFocus(DeltaSeconds);
	UpdateHold();
	UpdateLocomotion();
	UpdatePrompt();

	// footsteps, one a step of the walk (audio.md: the room's own sounds)
	const float Speed = GetVelocity().Size2D();
	if (Speed > 20.f && GetCharacterMovement()->IsMovingOnGround() && !bBodyHidden)
	{
		StepDistance += Speed * DeltaSeconds;
		if (StepDistance >= StepLength)
		{
			StepDistance = 0.f;
			LSWSound::Footstep(this, GetActorLocation() - FVector(0, 0, 86), 0.35f, LastStepTake);
		}
	}

	// pushed in hard by walls, the camera cranes up over her shoulder and looks down, rather than filling the screen with
	// the back of her head or losing her (the prologue's bath, Ch17's chair). Measured on the arm she would have, so the
	// rise does not feed back into how cramped it is.
	{
		const FVector From = CameraArm->GetComponentLocation();
		const FVector Want = From + GetControlRotation().RotateVector(FVector(-CameraArm->TargetArmLength, CameraArm->SocketOffset.Y, CameraArm->SocketOffset.Z));
		FHitResult Hit;
		const FCollisionQueryParams Q(SCENE_QUERY_STAT(LSWCrane), false, this);
		const float Room = GetWorld()->SweepSingleByChannel(Hit, From, Want, FQuat::Identity, CameraArm->ProbeChannel,
			FCollisionShape::MakeSphere(CameraArm->ProbeSize), Q) ? Hit.Distance / FMath::Max(FVector::Dist(From, Want), 1.f) : 1.f;
		Crane = FMath::FInterpTo(Crane, FMath::Clamp((0.6f - Room) / 0.4f, 0.f, 1.f), DeltaSeconds, 3.f);
		CameraArm->TargetOffset = FVector(0, 0, 55.f * Crane);
		FollowCamera->SetRelativeRotation(FRotator(-28.f * Crane, 0, 0));
	}

	// camera.md: walls push the camera in; too close and she is hidden rather than clipped
	if (!bBodyHidden && MetaHuman->GetChildActor())
	{
		const float Dist = FVector::Dist(FollowCamera->GetComponentLocation(), CameraArm->GetComponentLocation());
		MetaHuman->GetChildActor()->SetActorHiddenInGame(Dist < HideWhenCloserThan);
	}
}
