#pragma once

#include "GameFramework/Character.h"
#include "InputModes.h"
#include "EveningCharacter.generated.h"

class AInteractable;
class SPrompt;
class UBlendSpace;
class UCameraComponent;
class UChildActorComponent;
class UInputAction;
class UInputMappingContext;
class USkeletalMeshComponent;
class USpringArmComponent;
struct FInputActionValue;

/**
 * Rhea's mother on the walk home: third-person walking, the follow camera, noticing things and the
 * context key. Specs: design/gdd/input.md, camera.md, exploration-and-interaction.md,
 * small-hands-interactions.md. The MetaHuman (BP_Mum) rides along as a child actor; its body plays
 * the mannequin's idle/walk blend space by speed.
 */
UCLASS()
class AEveningCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AEveningCharacter();

	UPROPERTY(VisibleAnywhere, Category = "Evening")
	TObjectPtr<USpringArmComponent> CameraArm;

	UPROPERTY(VisibleAnywhere, Category = "Evening")
	TObjectPtr<UCameraComponent> FollowCamera;

	UPROPERTY(VisibleAnywhere, Category = "Evening")
	TObjectPtr<UChildActorComponent> MetaHuman;

	/** BP_Mum (set by Scripts/build_evening.py). */
	UPROPERTY(EditAnywhere, Category = "Evening")
	TSubclassOf<AActor> MetaHumanClass;

	/** Idle → walk by speed (cm/s), on the mannequin skeleton (Mum's skeleton accepts it as compatible). */
	UPROPERTY(EditAnywhere, Category = "Evening")
	TObjectPtr<UBlendSpace> Locomotion;

	/** exploration-and-interaction.md: a tired nurse walks; she does not run. */
	UPROPERTY(EditAnywhere, Category = "Evening|Tuning", meta = (ClampMin = 60, ClampMax = 200))
	float WalkSpeed = 110.f;

	UPROPERTY(EditAnywhere, Category = "Evening|Tuning", meta = (ClampMin = 60, ClampMax = 240))
	float UseRadius = 120.f;

	/** The cone in front of her that counts as "facing" a thing, in degrees either side. */
	UPROPERTY(EditAnywhere, Category = "Evening|Tuning", meta = (ClampMin = 20, ClampMax = 90))
	float FacingHalfAngle = 70.f;

	UPROPERTY(EditAnywhere, Category = "Evening|Tuning", meta = (ClampMin = 0, ClampMax = 2))
	float PromptDelay = 0.5f;

	/** input.md Formula 1: degrees per mouse count. */
	UPROPERTY(EditAnywhere, Category = "Evening|Tuning", meta = (ClampMin = 0.01, ClampMax = 0.2))
	float MouseSensitivity = 0.05f;

	/** input.md Formula 2. */
	UPROPERTY(EditAnywhere, Category = "Evening|Tuning", meta = (ClampMin = 45, ClampMax = 240))
	float StickLookRate = 100.f;

	UPROPERTY(EditAnywhere, Category = "Evening|Tuning")
	float PitchMin = -50.f;

	UPROPERTY(EditAnywhere, Category = "Evening|Tuning")
	float PitchMax = 25.f;

	/** camera.md: when walls push the camera this close, she is hidden rather than clipped. */
	UPROPERTY(EditAnywhere, Category = "Evening|Tuning", meta = (ClampMin = 10, ClampMax = 80))
	float HideWhenCloserThan = 75.f;   // 40 left the back of her head filling the screen against a wall (Ch17, the chair)

	/** Gives control to the player (Explore) or takes it away (Watch). */
	void SetPlayable(bool bPlayable);

	/** Hides her MetaHuman (the posed one takes over for the stroke). */
	void SetBodyHidden(bool bHide);

	/** The autopilot (-EveningAutoPlay) drives the same paths as the keys. */
	void SetAutopilotMove(const FVector& WorldDirection) { AutopilotMove = WorldDirection; }
	void PressUse();
	void ReleaseUse();

	AInteractable* GetFocus() const { return Focus.Get(); }
	/** The story's current target: it wins the prompt over anything else in reach. */
	void SetPreferredFocus(AInteractable* I) { Preferred = I; }
	bool IsHolding() const { return HoldTarget.IsValid(); }
	/** The waypoint: a marker on Target and the objective (Text) top left, while she can move. None clears it. -NoWaypoint hides it. */
	void SetGoal(AActor* Target, const FText& Text);
	const FInputModeRouter& GetModes() const { return Modes; }

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void NotifyControllerChanged() override;

private:
	void EnsureInput();
	void Move(const FInputActionValue& Value);
	void MouseLook(const FInputActionValue& Value);
	void StickLook(const FInputActionValue& Value);
	void AddLook(float Yaw, float Pitch);
	void OnUsePressed(const FInputActionValue&) { PressUse(); }
	void OnUseReleased(const FInputActionValue&) { ReleaseUse(); }
	void OnBack(const FInputActionValue&);
	void CancelHold();
	void UpdateFocus(float DeltaSeconds);
	void UpdateHold();
	void UpdateLocomotion();
	void UpdatePrompt();
	void UpdateGoal();
	USkeletalMeshComponent* GetBody() const;

	UPROPERTY(Transient) TObjectPtr<UInputMappingContext> Mapping;
	UPROPERTY(Transient) TObjectPtr<UInputAction> MoveAction;
	UPROPERTY(Transient) TObjectPtr<UInputAction> MouseLookAction;
	UPROPERTY(Transient) TObjectPtr<UInputAction> StickLookAction;
	UPROPERTY(Transient) TObjectPtr<UInputAction> UseAction;
	UPROPERTY(Transient) TObjectPtr<UInputAction> BackAction;

	FInputModeRouter Modes;
	FHoldTracker Hold;
	TWeakObjectPtr<AInteractable> Focus;
	TWeakObjectPtr<AInteractable> Preferred;
	TWeakObjectPtr<AInteractable> HoldTarget;
	TWeakObjectPtr<AActor> GoalTarget;
	float FocusTime = 0.f;
	FVector AutopilotMove = FVector::ZeroVector;
	bool bBodyHidden = false;
	float Crane = 0.f;   // 0..1: how far a cramped camera has risen over her shoulder (Tick)
	bool bLocomotionStarted = false;
	float StepDistance = 0.f;
	float StepLength = 72.f;  // one step of the walk (LSWDriveWalk)
	/** The last footstep take, so the next is a different one. */
	int32 LastStepTake = 0;
	float AsideClock = -1.f;
	TSharedPtr<SPrompt> Prompt;
};
