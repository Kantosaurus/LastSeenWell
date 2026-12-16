#pragma once

#include "GameFramework/Actor.h"
#include "EveningDirector.generated.h"

class AAmbientCat;
class AEveningCharacter;
class AInteractable;
class APrologueDirector;

/** One step of the self-play run: walk (through Via points) to Target, then use it. */
USTRUCT(BlueprintType)
struct FEveningAutoStep
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AutoPlay") TObjectPtr<AActor> Target;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AutoPlay") TArray<FVector> Via;
	/** Press Use on arrival (otherwise just walk there, e.g. into the street's exit). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AutoPlay") bool bUse = true;
	/** Stop this far from Target (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AutoPlay") float StopDistance = 70.f;
	/** Seconds to wait after the step before the next. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AutoPlay") float WaitAfter = 1.5f;
	/** Screenshot taken just before Use (empty = none). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AutoPlay") FString Shot;
};

/**
 * Runs the prologue's playable evening (design/gdd/chapter-and-scene-flow.md beats; the evening is
 * the prologue's Play beats): opening at the bus stop, the curtain cut home, the flat, the bath,
 * then the hand-off to the stroke (PrologueDirector). Records the facts interactions report — a
 * stand-in for Game State & Flags until that system is built. -PrologueAutoPlay plays it by itself;
 * -PrologueOnly skips straight to the stroke.
 */
UCLASS()
class AEveningDirector : public AActor
{
	GENERATED_BODY()

public:
	AEveningDirector();

	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AEveningCharacter> Player;
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<APrologueDirector> Stroke;
	/** Hidden until the stroke: the posed Mum, the phone, its light. */
	UPROPERTY(EditAnywhere, Category = "Evening") TArray<TObjectPtr<AActor>> HiddenUntilStroke;
	/** Hidden at the stroke: the cat ("not in any shot, not in the glass"). */
	UPROPERTY(EditAnywhere, Category = "Evening") TArray<TObjectPtr<AActor>> HiddenAtStroke;
	/** Walking into this (2D, within ExitRadius) ends the street: the curtain cut home. */
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AActor> StreetExit;
	UPROPERTY(EditAnywhere, Category = "Evening") float ExitRadius = 90.f;
	/** Where she stands, inside the front door, after the cut. */
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AActor> FlatStart;
	/** "Sit down" on the bath edge: her last act before the stroke. */
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AInteractable> Sit;
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AInteractable> CatBowl;
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AAmbientCat> Cat;
	/** The bus that brought her, pulling away at the start. */
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AActor> Bus;
	UPROPERTY(EditAnywhere, Category = "Evening") FVector BusDrive = FVector(-2500, 0, 0);  // Singapore keeps left: the kerb on the bus's left
	/** The bathroom door is open while she walks; closed behind her for the stroke. */
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<AActor> BathroomDoor;
	UPROPERTY(EditAnywhere, Category = "Evening") FTransform DoorClosed;
	/** The street at night, then the flat after the cut. */
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<class AAmbientSound> StreetSound;
	UPROPERTY(EditAnywhere, Category = "Evening") TObjectPtr<class AAmbientSound> FlatSound;

	/** chapter-and-scene-flow.md registry: curtain_out/in, cut_out/in (seconds). */
	UPROPERTY(EditAnywhere, Category = "Evening|Timing") float OpeningIn = 2.5f;
	UPROPERTY(EditAnywhere, Category = "Evening|Timing") float CurtainOut = 1.0f;
	UPROPERTY(EditAnywhere, Category = "Evening|Timing") float CurtainIn = 1.5f;
	UPROPERTY(EditAnywhere, Category = "Evening|Timing") float CutOut = 0.6f;
	UPROPERTY(EditAnywhere, Category = "Evening|Timing") float CutIn = 0.8f;

	UPROPERTY(EditAnywhere, Category = "Evening|AutoPlay") TArray<FEveningAutoStep> AutoSteps;

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	void OnUsed(AInteractable* Used);
	void CurtainHome();
	void HandOffToStroke(bool bFade);
	void Fade(float From, float To, float Seconds);
	void After(float Seconds, TFunction<void()> Then);
	void AutoPlay(float DeltaSeconds);
	void Shot(const FString& Name);

	TSet<FName> Facts;
	bool bHome = false;
	bool bStroke = false;
	float Clock = 0.f;
	FVector BusFrom;

	bool bAutoPlay = false;
	int32 Step = 0;
	int32 Via = 0;
	float StepClock = 0.f;
	enum class EAuto : uint8 { Walk, Settle, Holding, Wait } AutoState = EAuto::Walk;
	/** The waypoint's target (none: no marker) and its words. */
	AActor* NextGoal();
	FText GoalText;
	TSet<FString> ShotsTaken;
};
