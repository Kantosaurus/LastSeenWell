#pragma once

#include "GameFramework/Actor.h"
#include "LSWBodyAnim.h"
#include "NightDesk.generated.h"

class ACameraActor;
class AEveningCharacter;
class AInteractable;
class SCaption;
class SReviewScreen;
class USkeletalMeshComponent;

/** One fragment at booth 14 (vault: design/Julian Hacking Puzzles.md, The stamp; small-hands-interactions.md). */
USTRUCT(BlueprintType)
struct FReviewClip
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Review") int32 Number = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Review") FText Unit;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Review") FText Clip;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Review") FText Reference;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Review") bool bConsistentAllowed = true;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Review") bool bInconsistentAllowed = true;
	/** Recorded as <Fact> = Consistent / Inconsistent (empty: routine, not recorded). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Review") FName Fact;
};

/** One spoken line in a Watch beat, shown as text until Voice exists (dialogue-and-choices.md). */
USTRUCT(BlueprintType)
struct FSpokenLine
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Line") FText Speaker;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Line") FText Text;
	/** Silence before the line, seconds. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Line") float Pause = 0.8f;
	/** Shown before the line (a stand-in walks in, etc.). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Line") TObjectPtr<AActor> Reveal;
	/** Hidden before the line (someone has left). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Line") TObjectPtr<AActor> Hide;
};

/**
 * Chapter 1 after the prologue: The Night Desk, Day 9 22:00 to Day 10 (slice). Julian walks the Floor
 * to booth 14, stamps the night's fragments CONSISTENT or INCONSISTENT with a three-second hold, and
 * at 02:40 the pantry. Ends on the card "08:14" (Vance's chapter is not built yet).
 */
UCLASS()
class ANightDeskDirector : public AActor
{
	GENERATED_BODY()

public:
	ANightDeskDirector();

	UPROPERTY(EditAnywhere, Category = "NightDesk") TObjectPtr<AEveningCharacter> Player;
	UPROPERTY(EditAnywhere, Category = "NightDesk") TObjectPtr<AInteractable> Booth;
	UPROPERTY(EditAnywhere, Category = "NightDesk") TObjectPtr<ACameraActor> BoothCamera;
	UPROPERTY(EditAnywhere, Category = "NightDesk") TObjectPtr<ACameraActor> PantryCamera;
	/** Where Julian stands in the pantry (his coffee on the counter). */
	UPROPERTY(EditAnywhere, Category = "NightDesk") TObjectPtr<AActor> PantrySpot;
	UPROPERTY(EditAnywhere, Category = "NightDesk") TArray<FReviewClip> Clips;
	UPROPERTY(EditAnywhere, Category = "NightDesk") TArray<FSpokenLine> PantryLines;
	/** Hidden until the pantry: Vance, Faizal, the teh tarik. */
	UPROPERTY(EditAnywhere, Category = "NightDesk") TArray<TObjectPtr<AActor>> HiddenUntilPantry;

	UPROPERTY(EditAnywhere, Category = "NightDesk") FText OpeningCard;
	UPROPERTY(EditAnywhere, Category = "NightDesk") FText PantryCard;
	UPROPERTY(EditAnywhere, Category = "NightDesk") FText EndCard;
	UPROPERTY(EditAnywhere, Category = "NightDesk") FName NextLevel = TEXT("Floor0814");
	/** Julian's piece of the score, /Game/Audio/<Music>. */
	UPROPERTY(EditAnywhere, Category = "NightDesk") FName Music;

	/** small-hands-interactions.md: the stamp's hold is HoldConfirmTime, the same 3 s as Approve all. */
	UPROPERTY(EditAnywhere, Category = "NightDesk|Timing", meta = (ClampMin = 1, ClampMax = 6)) float StampHold = 3.f;
	/** chapter-and-scene-flow.md CardTime defaults: delay, text in, hold, text out. */
	UPROPERTY(EditAnywhere, Category = "NightDesk|Timing") float CardDelay = 0.5f;
	UPROPERTY(EditAnywhere, Category = "NightDesk|Timing") float CardTextIn = 2.0f;
	UPROPERTY(EditAnywhere, Category = "NightDesk|Timing") float CardHold = 3.0f;
	UPROPERTY(EditAnywhere, Category = "NightDesk|Timing") float CardTextOut = 1.5f;

	virtual void Tick(float DeltaSeconds) override;

	/** dialogue-and-choices.md line_time = clamp(1.2 + 0.05 × chars, 1.5, 8.0) (× LineScale 1). */
	static float LineTime(int32 Chars) { return FMath::Clamp(1.2f + 0.05f * Chars, 1.5f, 8.0f); }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	enum class EBeat : uint8 { Opening, Walk, Review, ToPantry, Pantry, End };
	void SetBeat(EBeat B);
	void OnBoothUsed(class AInteractable*);
	void OnStamped(bool bConsistent);
	void Fade(float From, float To, float Seconds);
	void Shot(const FString& Name);
	float CardTime() const { return CardDelay + CardTextIn + CardHold + CardTextOut; }

	TSharedPtr<SReviewScreen> Review;
	TSharedPtr<SCaption> Caption;
	EBeat Beat = EBeat::Opening;
	float BeatTime = 0.f;
	int32 ClipIndex = 0;
	int32 LineIndex = -1;
	float LineClock = 0.f;
	bool bAutoPlay = false;
	bool bLeaving = false;
	TSet<FString> ShotsTaken;
	TWeakObjectPtr<class UAudioComponent> Score;
	TWeakObjectPtr<class UAudioComponent> Voice;  // the pantry line being spoken (voice.md)
	FLSWCast People;  // Vance and Faizal: lip-sync and head turns (LSWBodyAnim.h)
	float Spoken = 0.f;                           // its clip's length; the line stays up at least this long
};
