#pragma once

#include "Audio.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

/**
 * The sounds in /Game/Audio (greybox sounds made by Scripts/make_audio.py; the score's piano pieces from Envato
 * Elements, docs/third-party-assets.md; both imported by Scripts/import_audio.py). A missing sound is silence, never an error.
 */
namespace LSWSound
{
	inline USoundBase* Get(const TCHAR* Name)
	{
		return Cast<USoundBase>(StaticLoadObject(USoundBase::StaticClass(), nullptr, *FString::Printf(TEXT("/Game/Audio/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet));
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
		USoundBase* S = Cast<USoundBase>(StaticLoadObject(USoundBase::StaticClass(), nullptr, *FString::Printf(TEXT("/Game/Voice/%s.%s"), *Key, *Key), nullptr, LOAD_NoWarn | LOAD_Quiet));
		if (!S) { return 0.f; }
		UE_LOG(LogAudio, Display, TEXT("voice: %s %.1fs"), *Key, S->GetDuration());
		// lines are delivered at -24 LUFS (audio.md Rule 15) and the game mix lifts the world by MixGainDb; voices keep their level
		float MixDb = 0.f;
		GConfig->GetFloat(TEXT("/Script/LastSeenWell.LSWGameMode"), TEXT("MixGainDb"), MixDb, GGameIni);
		Playing = UGameplayStatics::SpawnSound2D(Context, S, FMath::Pow(10.f, -MixDb / 20.f));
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
		if (UAudioComponent* A = Score.Get()) { A->SetVolumeMultiplier(FMath::Max(0.001f, 1.f - FMath::Clamp(Curtain, 0.f, 1.f))); }
	}

	/** Self-play QA: -RecordAudio bounces each map's final mix to Saved/BouncedWavFiles/<Map>.wav (offscreen runs have no speakers). */
	inline bool Recording() { return FParse::Param(FCommandLine::Get(), TEXT("RecordAudio")); }
	inline void RecordStart(const UObject* Context) { if (Recording()) { UAudioMixerBlueprintLibrary::StartRecordingOutput(Context, 900.f); } }
	inline void RecordStop(const UObject* Context)
	{
		if (Recording()) { UAudioMixerBlueprintLibrary::StopRecordingOutput(Context, EAudioRecordingExportType::WavFile, UGameplayStatics::GetCurrentLevelName(Context), FString()); }
	}

	inline void PlayAt(const UObject* Context, const TCHAR* Name, const FVector& At, float Volume = 1.f, float Pitch = 1.f)
	{
		if (USoundBase* S = Get(Name)) { UGameplayStatics::PlaySoundAtLocation(Context, S, At, Volume, Pitch); }
	}
}
