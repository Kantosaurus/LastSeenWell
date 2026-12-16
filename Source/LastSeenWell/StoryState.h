#pragma once

#include "GameFramework/SaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "StoryState.generated.h"

/** What a run keeps on disk (design/gdd/save-load.md: autosave at chapter boundaries). */
UCLASS()
class ULSWSave : public USaveGame
{
	GENERATED_BODY()
public:
	UPROPERTY() int32 Version = 1;
	UPROPERTY() FString Level;
	UPROPERTY() FString Title;
	UPROPERTY() FDateTime SavedAt;
	UPROPERTY() TMap<FName, FName> Facts;
	UPROPERTY() TMap<FName, float> Metrics;
};

/**
 * The run's facts and hidden metrics, kept across chapter loads (design/gdd/game-state-and-flags.md):
 * write-once facts; PTL, FMS, CD and each Echo's RS as raw 0..100 values; bands computed live and
 * fixed once at 20:00 on Day 29. Bands are read as facts "band.PTL" etc. Never shown as numbers.
 */
UCLASS()
class UStoryState : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override { Reset(); }

	/** Sets a fact. Facts are write-once: a second write is ignored and logged. */
	void Set(FName Key, FName Value);

	/** The fact's value, or Default when it was never set. "band.<Metric>" reads the band. */
	FName Get(FName Key, FName Default = NAME_None) const;

	bool Has(FName Key) const { return Facts.Contains(Key); }

	/** metric_write: clamp(before + delta, 0, 100). Ignored once the bands are fixed. */
	void AddMetric(FName Metric, float Delta);
	float GetMetric(FName Metric) const { const float* V = Metrics.Find(Metric); return V ? *V : 0.f; }

	/** live_band: the band name for a metric's current value. */
	FName Band(FName Metric) const;

	/** 20:00 on Day 29: the bands are written as facts and never move again. */
	void FixBands();

	/** New game: start values (game-state-and-flags.md registry). */
	void Reset();

	/** Autosave at a chapter's start, into the run's slot (save-load.md: three slots, one run each). */
	void SaveAt(const FString& Level, const FString& Title) const;
	bool Load(int32 Slot, FString& OutLevel);
	void SetSlot(int32 Slot) { ActiveSlot = Slot; }
	/** An ending was reached: the title rolls the credits before its menu. */
	bool bCredits = false;

	static constexpr int32 SlotCount = 3;
	static constexpr int32 NoSlot = -1;  // SetSlot(NoSlot): play on without saving (a level picked from the Chapters page)
	/** The slot's save, or null when empty. */
	static const ULSWSave* Peek(int32 Slot);
	/** The most recently saved slot, or -1. */
	static int32 Latest();

	static UStoryState* Of(const UObject* WorldContext);

private:
	TMap<FName, FName> Facts;
	TMap<FName, float> Metrics;
	int32 ActiveSlot = 0;
};

/**
 * Every chapter change goes through here. The game first opens the empty /Engine/Maps/Entry, which frees the old
 * chapter, and ALSWGameMode there opens Next a few frames later, once the GPU has released it. Loading one chapter
 * straight into the next held both in VRAM at once and overflowed an 8 GB card into system memory: Ch02 -> Ch03 and
 * Ch06 -> Ch07 dropped to 3-8 fps and Ch07 hung the GPU (packaged self-play, 2026-12-09).
 */
void LSWOpenLevel(const UObject* WorldContext, FName Next);
