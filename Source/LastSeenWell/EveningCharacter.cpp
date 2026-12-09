#include "EveningCharacter.h"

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
	AddLook(Counts.X * MouseSensitivity, Counts.Y * MouseSensitivity);  // input.md Formula 1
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
	if (UAnimSingleNodeInstance* Node = Body->GetSingleNodeInstance())
	{
		Node->SetBlendSpacePosition(FVector(0, GetVelocity().Size2D(), 0));  // BS_Idle_Walk_Run: X direction, Y speed (cm/s)
	}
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

	// footsteps, one per ~72 cm walked (audio.md: the room's own sounds)
	const float Speed = GetVelocity().Size2D();
	if (Speed > 20.f && GetCharacterMovement()->IsMovingOnGround() && !bBodyHidden)
	{
		StepDistance += Speed * DeltaSeconds;
		if (StepDistance >= 72.f)
		{
			StepDistance = 0.f;
			LSWSound::PlayAt(this, TEXT("sfx_step"), GetActorLocation() - FVector(0, 0, 86), 0.35f, FMath::FRandRange(0.9f, 1.1f));
		}
	}

	// camera.md: walls push the camera in; too close and she is hidden rather than clipped
	if (!bBodyHidden && MetaHuman->GetChildActor())
	{
		const float Dist = FVector::Dist(FollowCamera->GetComponentLocation(), CameraArm->GetComponentLocation());
		MetaHuman->GetChildActor()->SetActorHiddenInGame(Dist < HideWhenCloserThan);
	}
}
