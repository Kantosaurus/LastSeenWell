#pragma once

#include "Audio.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Options.h"
#include "Sound/SoundAttenuation.h"
#include "UObject/StrongObjectPtr.h"
#include "Sound/SoundBase.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"

/**
 * The sounds in /Game/Audio (greybox sounds made by Scripts/make_audio.py; the score's piano pieces from Envato
 * Elements, docs/third-party-assets.md; both imported by Scripts/import_audio.py). A missing sound is silence, never an error.
 */
namespace LSWSound
{
	inline USoundBase* Get(const TCHAR* Name)
	{
		const FString Package = FString::Printf(TEXT("/Game/Audio/%s"), Name);
		if (!FPackageName::DoesPackageExist(Package)) { return nullptr; }  // the loader warns on a missing package even with LOAD_NoWarn
		return Cast<USoundBase>(StaticLoadObject(USoundBase::StaticClass(), nullptr, *FString::Printf(TEXT("%s.%s"), *Package, Name), nullptr, LOAD_NoWarn | LOAD_Quiet));
	}

	/**
	 * A spoken line's clip (design/gdd/voice.md): /Game/Voice/vo_<FNV-1a of "SPEAKER|text">, made by Scripts/voice_lines.py
	 * from the same text. A changed line has no clip and stays text, so a stale take can never play.
	 */
	inline FString VoiceKey(const FText& Speaker, const FText& Text)
	{
		const FTCHARToUTF8 U(*(Speaker.ToString().ToUpper() + TEXT("|") + Text.ToString()));
		uint32 H = 2166136261u;
		for (int32 I = 0; I < U.Length(); ++I) { H = (H ^ uint8(U.Get()[I])) * 16777619u; }
		return FString::Printf(TEXT("vo_%08x"), H);
	}

	/** Plays the line's voice if it has one; returns its length in seconds (0: text only). Stops the previous line. */
	inline float Speak(const UObject* Context, const FText& Speaker, const FText& Text, TWeakObjectPtr<UAudioComponent>& Playing)
	{
		if (UAudioComponent* A = Playing.Get()) { A->Stop(); }
		Playing = nullptr;
		if (Speaker.IsEmpty() || Text.IsEmpty()) { return 0.f; }
		const FString Key = VoiceKey(Speaker, Text);
		if (!FPackageName::DoesPackageExist(TEXT("/Game/Voice/") + Key)) { return 0.f; }   // screens and notices are text only
		USoundBase* S = Cast<USoundBase>(StaticLoadObject(USoundBase::StaticClass(), nullptr, *FString::Printf(TEXT("/Game/Voice/%s.%s"), *Key, *Key), nullptr, LOAD_NoWarn | LOAD_Quiet));
		if (!S) { return 0.f; }
		UE_LOG(LogAudio, Display, TEXT("voice: %s %.1fs frame=%llu"), *Key, S->GetDuration(), uint64(GFrameCounter));  // frame: the trailer lays the take under its clip
		// lines are delivered at -24 LUFS (audio.md Rule 15) and the game mix lifts the world by MixGainDb; voices keep their level
		float MixDb = 0.f;
		GConfig->GetFloat(TEXT("/Script/LastSeenWell.LSWGameMode"), TEXT("MixGainDb"), MixDb, GGameIni);
		Playing = UGameplayStatics::SpawnSound2D(Context, S, FMath::Max(0.001f, FMath::Pow(10.f, -MixDb / 20.f) * LSWOptions::Voices()));
		return S->GetDuration();
	}

	inline void Play2D(const UObject* Context, const TCHAR* Name, float Volume = 1.f, float Pitch = 1.f)
	{
		if (USoundBase* S = Get(Name)) { UGameplayStatics::PlaySound2D(Context, S, Volume, Pitch); }
	}

	/**
	 * The score (design/gdd/audio.md Rule 3, revised 2026-11-09): one looping piano piece, started silent. Ride keeps it
	 * under the picture: it falls with the curtain and rises with it, so every card plays in silence (Rule 5).
	 */
	inline TWeakObjectPtr<UAudioComponent> Score(const UObject* Context, FName Piece)
	{
		USoundBase* S = Piece.IsNone() ? nullptr : Get(*Piece.ToString());
		if (!Piece.IsNone()) { UE_LOG(LogAudio, Display, TEXT("score: %s%s"), *Piece.ToString(), S ? TEXT("") : TEXT(" (missing: silence)")); }
		return S ? UGameplayStatics::SpawnSound2D(Context, S, 0.001f) : nullptr;
	}

	inline void Ride(const TWeakObjectPtr<UAudioComponent>& Score, float Curtain)
	{
		if (UAudioComponent* A = Score.Get()) { A->SetVolumeMultiplier(FMath::Max(0.001f, (1.f - FMath::Clamp(Curtain, 0.f, 1.f)) * LSWOptions::Music())); }
	}

	/** Self-play QA: -RecordAudio bounces each map's final mix to Saved/BouncedWavFiles/<Map>.wav (offscreen runs have no speakers). */
	inline bool Recording() { return FParse::Param(FCommandLine::Get(), TEXT("RecordAudio")); }
	inline void RecordStart(const UObject* Context) { if (Recording()) { UAudioMixerBlueprintLibrary::StartRecordingOutput(Context, 900.f); } }
	inline void RecordStop(const UObject* Context)
	{
		if (Recording()) { UAudioMixerBlueprintLibrary::StopRecordingOutput(Context, EAudioRecordingExportType::WavFile, UGameplayStatics::GetCurrentLevelName(Context), FString()); }
	}

	inline void PlayAt(const UObject* Context, const TCHAR* Name, const FVector& At, float Volume = 1.f, float Pitch = 1.f,
		USoundAttenuation* Attenuation = nullptr)
	{
		if (USoundBase* S = Get(Name)) { UGameplayStatics::PlaySoundAtLocation(Context, S, At, Volume, Pitch, 0.f, Attenuation); }
	}
	/** A step heard from where it is, gone by about 15 m: a neighbour in the corridor, a passer-by on the deck. */
	inline USoundAttenuation* NearbyAttenuation()
	{
		static TStrongObjectPtr<USoundAttenuation> A;
		if (!A.IsValid())
		{
			A.Reset(NewObject<USoundAttenuation>(GetTransientPackage()));
			A->Attenuation.bAttenuate = true;
			A->Attenuation.bSpatialize = true;
			A->Attenuation.AttenuationShapeExtents = FVector(150.f, 0.f, 0.f);
			A->Attenuation.FalloffDistance = 1350.f;
		}
		return A.Get();
	}
	/**
	 * One footfall at Feet by Walker, on whatever floor is under them: sfx_step_<tile|hard|carpet|wood>_<k>, single steps
	 * cut and levelled by Scripts/process_sfx.py, never the same take twice running (LastTake). A floor's set comes from
	 * its material's name. Without the sets imported, the one tile step, pitched per surface.
	 */
	inline void Footstep(const AActor* Walker, const FVector& Feet, float Volume, int32& LastTake, USoundAttenuation* Attenuation = nullptr)
	{
		const TCHAR* Set = TEXT("tile");
		float Pitch = 1.f, Old = 1.f;
		FHitResult Floor;
		const FCollisionQueryParams Q(SCENE_QUERY_STAT(LSWStep), false, Walker);
		if (Walker->GetWorld()->LineTraceSingleByChannel(Floor, Feet + FVector(0, 0, 86), Feet - FVector(0, 0, 114), ECC_Visibility, Q) && Floor.GetComponent())
		{
			const UMaterialInterface* M = Floor.GetComponent()->GetMaterial(0);
			const FString N = M ? M->GetName().ToLower() : FString();
			if (N.Contains(TEXT("carpet")) || N.Contains(TEXT("rug"))) { Set = TEXT("carpet"); Old = 0.35f; Pitch = 0.72f; }  // muffled
			else if (N.Contains(TEXT("crete")) || N.Contains(TEXT("asphalt")) || N.Contains(TEXT("street")) || N.Contains(TEXT("pavement"))
				|| N.Contains(TEXT("granite")) || N.Contains(TEXT("road"))) { Set = TEXT("hard"); Old = 1.2f; Pitch = 0.9f; }
			else if (N.Contains(TEXT("wood")) || N.Contains(TEXT("parquet")) || N.Contains(TEXT("vinyl")) || N.Contains(TEXT("plank"))) { Set = TEXT("wood"); Old = 0.85f; Pitch = 0.84f; }
		}
		static TMap<FString, int32> Takes;  // how many takes each set has, probed once
		int32& Count = Takes.FindOrAdd(Set, -1);
		if (Count < 0) { Count = 0; while (Count < 16 && Get(*FString::Printf(TEXT("sfx_step_%s_%d"), Set, Count + 1))) { ++Count; } }
		if (Count == 0)
		{
			PlayAt(Walker, TEXT("sfx_step"), Feet, Volume * Old * FMath::FRandRange(0.85f, 1.f), Pitch * FMath::FRandRange(0.93f, 1.07f), Attenuation);
			return;
		}
		int32 Take = FMath::RandRange(1, Count);
		if (Count > 1 && Take == LastTake) { Take = Take % Count + 1; }
		LastTake = Take;
		PlayAt(Walker, *FString::Printf(TEXT("sfx_step_%s_%d"), Set, Take), Feet, Volume * FMath::FRandRange(0.85f, 1.f), FMath::FRandRange(0.96f, 1.04f), Attenuation);  // each set's own level is baked in
	}
}
