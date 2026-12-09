#pragma once

#include "GameFramework/Actor.h"
#include "MvpChapters.generated.h"

class ACameraActor;
class AEveningCharacter;
class AInteractable;
class SBatchScreen;
class SCaption;
class STracker;

/**
 * Shared beats for the MVP chapters after the Night Desk (design/gdd/chapter-and-scene-flow.md):
 * an opening card out of black, a walk to the thing the chapter is about, a curtain, the minimal
 * Symbiosis Tracker between chapters, and the hand-off to the next map.
 */
UCLASS(Abstract)
class AChapterDirector : public AActor
{
	GENERATED_BODY()

public:
	AChapterDirector();

	UPROPERTY(EditAnywhere, Category = "Chapter") TObjectPtr<AEveningCharacter> Player;
	/** The object the chapter's walk ends at (the console, the mug). */
	UPROPERTY(EditAnywhere, Category = "Chapter") TObjectPtr<AInteractable> Focus;
	UPROPERTY(EditAnywhere, Category = "Chapter") FText OpeningCard;
	/** Shown in the save slot ("Chapter 10 · The Row"). */
	UPROPERTY(EditAnywhere, Category = "Chapter") FText ChapterTitle;
	/** Empty: the next map opens without the Tracker. */
	UPROPERTY(EditAnywhere, Category = "Chapter") FText TrackerButton;
	/** Empty after the last chapter: the title card, then quit. */
	UPROPERTY(EditAnywhere, Category = "Chapter") FName NextLevel;
	UPROPERTY(EditAnywhere, Category = "Chapter") FText TitleCard;
	/** The chapter's piece of the score, /Game/Audio/<Music> (one per voice); the Tracker plays the title's. */
	UPROPERTY(EditAnywhere, Category = "Chapter") FName Music;

	/** chapter-and-scene-flow.md CardTime defaults. */
	UPROPERTY(EditAnywhere, Category = "Chapter|Timing") float CardDelay = 0.5f;
	UPROPERTY(EditAnywhere, Category = "Chapter|Timing") float CardTextIn = 2.0f;
	UPROPERTY(EditAnywhere, Category = "Chapter|Timing") float CardHold = 3.0f;
	UPROPERTY(EditAnywhere, Category = "Chapter|Timing") float CardTextOut = 1.5f;

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	enum class EBeat : uint8 { Opening, Walk, Scene, Closing, Tracker, Title };
	void SetBeat(EBeat B);
	/** The chapter's own part, between the walk and the curtain. Call EndScene() when done. */
	virtual void BeginScene() {}
	virtual void TickScene(float DeltaSeconds) {}
	/** What the Tracker shows when this chapter has ended. */
	virtual int32 TrackerMug() const { return 0; }
	void EndScene() { SetBeat(EBeat::Closing); }
	void Shot(const FString& Name);
	void ShowLine(const FText& Speaker, const FText& Line);

	TSharedPtr<SCaption> Caption;
	TSharedPtr<STracker> Tracker;
	EBeat Beat = EBeat::Opening;
	float BeatTime = 0.f;
	float LineTime = -1.f;
	bool bAutoPlay = false;
	TWeakObjectPtr<class UAudioComponent> Score, TrackerScore;

private:
	void OnFocusUsed(AInteractable*);
	float CardTime() const { return CardDelay + CardTextIn + CardHold + CardTextOut; }
	float CardAlphaAt(float T) const;
	bool bLeaving = false;
	float LineShown = 0.f;
	TSet<FString> ShotsTaken;
};

/**
 * ch10, Vance, Day 10, 08:14 (design/gdd/synergy-mechanic.md Rule 13; vault prototype slice step 3):
 * the forty rows the night's stamps produced, Maya's row 19 among them. Opening a row holds the clock.
 * Approve all is a three-second hold; Defer on row 19 is a hold, then an authored justification typed
 * by any key. Writes state.Row19 = Purged / Deferred.
 */
UCLASS()
class AFloor0814Director : public AChapterDirector
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, Category = "08:14") TObjectPtr<ACameraActor> ConsoleCamera;
	UPROPERTY(EditAnywhere, Category = "08:14", meta = (ClampMin = 1, ClampMax = 6)) float HoldTime = 3.f;
	UPROPERTY(EditAnywhere, Category = "08:14") FString Justification = TEXT("Family contact pending. Hold for review.");

protected:
	virtual void BeginScene() override;
	virtual void TickScene(float DeltaSeconds) override;
	virtual int32 TrackerMug() const override { return 0; }  // world first: the mug is an outline until Rhea's chapter is played
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	TSharedPtr<SBatchScreen> Batch;
	int32 AutoStep = 0;
	float AutoClock = 0.f;
};

/**
 * ch11, Rhea, Day 11, 07:40: two mugs, or one (synergy-mechanic.md, SecondMug). Two: the second mug
 * full by the kettle, hers to pour away. One: Maya's mug beside the empty place.
 */
UCLASS()
class AKitchenDirector : public AChapterDirector
{
	GENERATED_BODY()

public:
	/** "Pour it away": the second mug, full (Two). */
	UPROPERTY(EditAnywhere, Category = "07:40") TObjectPtr<AInteractable> SecondMug;
	/** "Reach for your mug": the empty place (One). */
	UPROPERTY(EditAnywhere, Category = "07:40") TObjectPtr<AInteractable> EmptyPlace;
	UPROPERTY(EditAnywhere, Category = "07:40") FText LineTwo;
	UPROPERTY(EditAnywhere, Category = "07:40") FText LineOne;

protected:
	virtual void BeginPlay() override;
	virtual void BeginScene() override;
	virtual void TickScene(float DeltaSeconds) override;
	virtual int32 TrackerMug() const override { return bOne ? 2 : 1; }

private:
	bool bOne = false;
};
