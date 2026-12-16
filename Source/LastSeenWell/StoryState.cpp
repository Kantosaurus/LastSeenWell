#include "StoryState.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

DEFINE_LOG_CATEGORY_STATIC(LogStory, Log, All);

namespace
{
	FString SlotName(int32 Slot) { return FString::Printf(TEXT("LastSeenWell_Slot%d"), Slot); }

	/** Edges and names (game-state-and-flags.md; vault mechanics notes). */
	struct FBandDef { const TCHAR* Metric; TArray<float> Edges; TArray<const TCHAR*> Names; };
	const TArray<FBandDef>& Defs()
	{
		static const TArray<FBandDef> D = {
			{TEXT("PTL"), {30, 60}, {TEXT("Quiet"), TEXT("Noticed"), TEXT("Wanted")}},
			{TEXT("FMS"), {30, 60}, {TEXT("Frayed"), TEXT("Strained"), TEXT("Steady")}},
			{TEXT("CD"), {30, 60}, {TEXT("Loyal"), TEXT("Wavering"), TEXT("Defiant")}},
			{TEXT("RS_Julian"), {50, 70, 90}, {TEXT("Nominal"), TEXT("Anomalous"), TEXT("Flagged"), TEXT("Broken")}},
			{TEXT("RS_Maya"), {50, 70, 90}, {TEXT("Nominal"), TEXT("Anomalous"), TEXT("Flagged"), TEXT("Broken")}},
		};
		return D;
	}
}

void UStoryState::Reset()
{
	Facts.Reset();
	Metrics = {{TEXT("PTL"), 10.f}, {TEXT("FMS"), 45.f}, {TEXT("CD"), 15.f}, {TEXT("RS_Julian"), 72.f}, {TEXT("RS_Maya"), 48.f}};
}

void UStoryState::Set(FName Key, FName Value)
{
	if (const FName* Old = Facts.Find(Key))
	{
		if (*Old != Value) { UE_LOG(LogStory, Warning, TEXT("%s is already %s; %s ignored (facts are write-once)"), *Key.ToString(), *Old->ToString(), *Value.ToString()); }
		return;
	}
	Facts.Add(Key, Value);
	UE_LOG(LogStory, Display, TEXT("%s = %s"), *Key.ToString(), *Value.ToString());
}

FName UStoryState::Get(FName Key, FName Default) const
{
	if (const FName* V = Facts.Find(Key)) { return *V; }
	const FString K = Key.ToString();
	if (K.StartsWith(TEXT("band."))) { return Band(FName(*K.Mid(5))); }  // live until fixed
	return Default;
}

void UStoryState::AddMetric(FName Metric, float Delta)
{
	if (Facts.Contains(TEXT("run.BandsFixed"))) { return; }  // nothing moves after 20:00 on Day 29
	float& V = Metrics.FindOrAdd(Metric);
	V = FMath::Clamp(V + Delta, 0.f, 100.f);
	UE_LOG(LogStory, Display, TEXT("%s %+.0f"), *Metric.ToString(), Delta);  // the log is for testing; the player never sees it
}

FName UStoryState::Band(FName Metric) const
{
	for (const FBandDef& D : Defs())
	{
		if (Metric != D.Metric) { continue; }
		const float V = GetMetric(Metric);
		int32 I = 0;
		while (I < D.Edges.Num() && V >= D.Edges[I]) { ++I; }
		return D.Names[I];
	}
	return NAME_None;
}

void UStoryState::FixBands()
{
	for (const FBandDef& D : Defs()) { Set(FName(*FString::Printf(TEXT("band.%s"), D.Metric)), Band(D.Metric)); }
	Set(TEXT("run.BandsFixed"), TEXT("Yes"));
}

void UStoryState::SaveAt(const FString& Level, const FString& Title) const
{
	if (ActiveSlot == NoSlot) { return; }
	ULSWSave* S = Cast<ULSWSave>(UGameplayStatics::CreateSaveGameObject(ULSWSave::StaticClass()));
	S->Level = Level;
	S->Title = Title;
	S->SavedAt = FDateTime::Now();
	S->Facts = Facts;
	S->Metrics = Metrics;
	UGameplayStatics::SaveGameToSlot(S, SlotName(ActiveSlot), 0);
}

bool UStoryState::Load(int32 Slot, FString& OutLevel)
{
	const ULSWSave* S = Peek(Slot);
	if (!S) { return false; }
	Facts = S->Facts;
	Metrics = S->Metrics;
	OutLevel = S->Level;
	ActiveSlot = Slot;
	return true;
}

const ULSWSave* UStoryState::Peek(int32 Slot)
{
	if (!UGameplayStatics::DoesSaveGameExist(SlotName(Slot), 0)) { return nullptr; }
	const ULSWSave* S = Cast<ULSWSave>(UGameplayStatics::LoadGameFromSlot(SlotName(Slot), 0));
	return S && S->Version == 1 ? S : nullptr;  // a save from another version is never half-read
}

int32 UStoryState::Latest()
{
	int32 Best = -1;
	FDateTime When;
	for (int32 I = 0; I < SlotCount; ++I)
	{
		if (const ULSWSave* S = Peek(I); S && (Best < 0 || S->SavedAt > When)) { Best = I; When = S->SavedAt; }
	}
	return Best;
}

UStoryState* UStoryState::Of(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
	return GI ? GI->GetSubsystem<UStoryState>() : nullptr;
}
