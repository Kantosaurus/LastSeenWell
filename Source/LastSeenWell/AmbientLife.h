#pragma once

#include "GameFramework/Actor.h"
#include "AmbientLife.generated.h"

class UBlendSpace;
class UChildActorComponent;
class USkeletalMeshComponent;
class UStaticMeshComponent;

/**
 * Someone going about their day (design/gdd/ambient-npc-behaviour.md): a MetaHuman that walks a loop of
 * points, pausing at each, never in the player's way (no collision). Background performers only.
 */
UCLASS()
class AAmbientWalker : public AActor
{
	GENERATED_BODY()

public:
	AAmbientWalker();

	/** The MetaHuman (BP_<Name>) who walks; its "Body" plays the mannequin's idle/walk blend space. */
	UPROPERTY(EditAnywhere, Category = "Walker") TSubclassOf<AActor> MetaHumanClass;
	UPROPERTY(VisibleAnywhere, Category = "Walker") TObjectPtr<UChildActorComponent> MetaHuman;
	/** The loop, in world space (Z ignored: the walker stays on the floor it starts on). */
	UPROPERTY(EditAnywhere, Category = "Walker") TArray<FVector> Points;
	UPROPERTY(EditAnywhere, Category = "Walker", meta = (ClampMin = 40, ClampMax = 200)) float Speed = 95.f;
	/** Seconds standing at each point. */
	UPROPERTY(EditAnywhere, Category = "Walker", meta = (ClampMin = 0, ClampMax = 30)) float Pause = 3.f;

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY() TObjectPtr<UBlendSpace> Locomotion;
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Body;  // the MetaHuman's, found at BeginPlay
	int32 Next = 0;
	float Waited = 0.f;
	float CurrentSpeed = 0.f;
	float StepDistance = 0.f;  // walked since the last footstep
	int32 LastStepTake = 0;
};

UENUM(BlueprintType)
enum class EAmbientMotionKind : uint8
{
	Rotate,   // a ceiling fan: turns about Z at Rate degrees/second
	Pass,     // a bus, a car, a train: from here by Offset over Period, a pause, then again from the start
	Peck,     // a myna or a pigeon: small hops and pecks around where it started, turning now and then
	Flicker,  // a tired fluorescent tube or a TV: Light's intensity wavers
	Sway,     // laundry on a bamboo pole, a hanging sign: a slow swing about X
};

/** Small motion that makes a place feel inhabited. Its mesh is set by the level script. */
UCLASS()
class AAmbientMotion : public AActor
{
	GENERATED_BODY()

public:
	AAmbientMotion();

	UPROPERTY(VisibleAnywhere, Category = "Motion") TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY(EditAnywhere, Category = "Motion") EAmbientMotionKind Mode = EAmbientMotionKind::Rotate;
	/** Rotate: degrees/second. Peck: hops/minute. Flicker: changes/second. Sway: swings/minute. */
	UPROPERTY(EditAnywhere, Category = "Motion") float Rate = 120.f;
	/** Pass: where it travels to, relative to its start. */
	UPROPERTY(EditAnywhere, Category = "Motion") FVector Offset = FVector(3000, 0, 0);
	/** Pass: seconds to travel; then Gap seconds unseen before it comes again. */
	UPROPERTY(EditAnywhere, Category = "Motion") float Period = 8.f;
	UPROPERTY(EditAnywhere, Category = "Motion") float Gap = 12.f;
	/** Pass: stop halfway for this long (a bus at its stop, a train at the platform). */
	UPROPERTY(EditAnywhere, Category = "Motion") float Dwell = 0.f;
	/** Flicker: the light whose intensity wavers (its own intensity is the steady value). */
	UPROPERTY(EditAnywhere, Category = "Motion") TObjectPtr<AActor> Light;
	/** Seconds before the motion starts, so several fans or birds are never in step. */
	UPROPERTY(EditAnywhere, Category = "Motion") float Phase = 0.f;

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	FVector Start;
	FRotator StartRot;
	float Clock = 0.f;
	float BaseIntensity = -1.f;
	FRandomStream Random{4417};
	FVector HopFrom, HopTo;
	float HopClock = 0.f;
	float CutAt = 0.f, CutLevel = 1.f;  // Flicker at a TV's rate: when the picture next cuts, and how bright it is now
};
