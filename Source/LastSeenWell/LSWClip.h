#pragma once

#include "Containers/Ticker.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

/**
 * Trailer capture: -LSWClips="Ch21_19_choice:120,e00_open:150" saves that many consecutive frames, UI included, from the
 * moment the named self-play shot comes up, as Saved/Screenshots/<platform>/clip_<shot>_<frame>.png. Run it on a fixed
 * clock (-benchmark -fps=30) so the frames are evenly spaced. r.DumpingMovie can't do this: it leaves the UI out (the
 * subtitles, the choices, the phone). A clip that comes up while another is recording ends that one.
 */
namespace LSWClip
{
	inline void Shot(const FString& Name)
	{
		static const TMap<FString, int32> Clips = []
		{
			TMap<FString, int32> M;
			FString List;
			if (FParse::Value(FCommandLine::Get(), TEXT("LSWClips="), List, false))
			{
				TArray<FString> Parts;
				List.ParseIntoArray(Parts, TEXT(","));
				for (const FString& P : Parts)
				{
					FString K, V;
					if (P.Split(TEXT(":"), &K, &V)) { M.Add(K.TrimStartAndEnd(), FCString::Atoi(*V)); }
				}
			}
			return M;
		}();
		static FString Live;
		static int32 Frame = 0, Left = 0;
		const int32* N = Clips.Find(Name);
		if (!N) { return; }
		UE_LOGF(LogTemp, Display, "LSWClip %ls: %d frames frame=%llu%ls", *Name, *N, uint64(GFrameCounter), Left > 0 ? TEXT(" (ends the one recording)") : TEXT(""));
		Live = Name;
		Frame = 0;
		Left = *N;
		static const FTSTicker::FDelegateHandle Handle = FTSTicker::GetCoreTicker().AddTicker(TEXT("LSWClip"), 0.f, [](float)
		{
			if (Left > 0)
			{
				FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("clip_%s_%04d"), *Live, Frame++), true, false);
				--Left;
			}
			return true;
		});
	}
}
