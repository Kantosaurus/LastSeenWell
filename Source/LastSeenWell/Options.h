#pragma once

#include "AudioDevice.h"
#include "Engine/Engine.h"
#include "Misc/ConfigCacheIni.h"

/**
 * The player's options (menus-and-settings.md): three volumes and the subtitle size, kept in GameUserSettings.ini so
 * they survive a reinstall of the game but not of the user's profile. Quality and the window go through UGameUserSettings.
 */
namespace LSWOptions
{
	inline const TCHAR* const Section = TEXT("/Script/LastSeenWell.Options");

	inline float Get(const TCHAR* Key, float Default = 1.f)
	{
		float V = Default;
		if (GConfig) { GConfig->GetFloat(Section, Key, V, GGameUserSettingsIni); }
		return V;
	}
	inline void Set(const TCHAR* Key, float V)
	{
		if (!GConfig) { return; }
		GConfig->SetFloat(Section, Key, V, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}

	inline float Master() { return FMath::Clamp(Get(TEXT("Master")), 0.f, 1.f); }
	inline float Music() { return FMath::Clamp(Get(TEXT("Music")), 0.f, 1.f); }
	inline float Voices() { return FMath::Clamp(Get(TEXT("Voices")), 0.f, 1.f); }
	/** Mouse look speed, 0.1-1 in tenths (shown 1-10); 0.5 is the designed speed (0.05 deg per count: the MouseX/Y/2D axis scale in DefaultInput.ini is 1, not the engine's 0.07), so the multiplier runs 0.2x-2x. */
	inline float Mouse() { return FMath::Clamp(Get(TEXT("Mouse"), 0.5f), 0.1f, 1.f); }
	inline float MouseScale() { return 2.f * Mouse(); }

	/** 0 small, 1 medium (the default), 2 large. */
	inline int32 Subtitles() { return FMath::Clamp(FMath::RoundToInt(Get(TEXT("Subtitles"))), 0, 2); }
	inline float SubtitleScale() { static const float K[] = {0.85f, 1.f, 1.3f}; return K[Subtitles()]; }

	/**
	 * The device's primary volume: the game mix's lift (ALSWGameMode::MixGainDb, DefaultGame.ini) times the player's master
	 * volume. Music and voices are scaled where they are played (LSWSound).
	 */
	inline void ApplyAudio()
	{
		if (!GEngine || !GConfig) { return; }
		float MixDb = 0.f;
		GConfig->GetFloat(TEXT("/Script/LastSeenWell.LSWGameMode"), TEXT("MixGainDb"), MixDb, GGameIni);
		if (FAudioDeviceHandle D = GEngine->GetMainAudioDevice()) { D->SetTransientPrimaryVolume(FMath::Pow(10.f, MixDb / 20.f) * Master()); }
	}
}
