#pragma once

#include "CoreMinimal.h"

/** Input modes (design/gdd/input.md, Core Rules 2–5). */
enum class EInputMode : uint8 { Explore, Hands, Typing, Choice, Watch, Menu };

/** Who asked for a mode. Only Scripted Sequences may end Watch (input.md, Edge Cases). */
enum class EModeRequester : uint8 { Exploration, SmallHands, Dialogue, ScriptedSequences, Menus, ChapterFlow };

/**
 * One mode at a time, requested by the system that owns the moment. Plain C++ so it can be
 * driven by tests with no world: input.md Rule 3 (requests replace; Menu is an overlay),
 * the same-frame priority rule and the "only Scripted Sequences ends Watch" rule.
 */
class FInputModeRouter
{
public:
	EInputMode GetMode() const { return bMenuOpen ? EInputMode::Menu : Mode; }
	EInputMode GetModeUnderMenu() const { return Mode; }
	int32 GetWarnings() const { return Warnings; }

	/** Returns true if the request took effect (Menu overlay counts). */
	bool Request(EInputMode NewMode, EModeRequester By)
	{
		if (NewMode == EInputMode::Menu) { bMenuOpen = true; return true; }
		if (Mode == EInputMode::Watch && By != EModeRequester::ScriptedSequences)
		{
			++Warnings;  // a sequence holds control; only its own end gives it back
			return false;
		}
		Mode = NewMode;  // under an open Menu this replaces the remembered mode
		return true;
	}

	void CloseMenu() { bMenuOpen = false; }

	/** Same-frame priority (input.md Edge Cases): Menu > Watch > Choice > Typing = Hands > Explore. */
	static int32 Priority(EInputMode M)
	{
		switch (M)
		{
		case EInputMode::Menu: return 4;
		case EInputMode::Watch: return 3;
		case EInputMode::Choice: return 2;
		case EInputMode::Typing:
		case EInputMode::Hands: return 1;
		default: return 0;
		}
	}

	/** Movement and look are live only while exploring (input.md Rule 1 table). */
	bool AllowsMoveAndLook() const { return GetMode() == EInputMode::Explore; }
	bool AllowsUse() const { const EInputMode M = GetMode(); return M == EInputMode::Explore || M == EInputMode::Hands || M == EInputMode::Choice; }

private:
	EInputMode Mode = EInputMode::Watch;  // nothing is the player's until a beat hands control
	bool bMenuOpen = false;
	int32 Warnings = 0;
};

/**
 * Use / Erase press timing (input.md Rule 6, Formula 4). Times are real seconds, injected so
 * tests need no clock. Held is reported only from HoldThreshold × HoldScale; Released carries the
 * whole duration; Cancel replaces Released when something else ends the press.
 */
struct FHoldTracker
{
	float HoldThreshold = 0.35f;
	float HoldScale = 1.f;

	bool IsDown() const { return DownAt >= 0.0; }
	void Press(double Now) { DownAt = Now; }

	/** The held duration this frame, or a negative value while under the threshold (no Held event). */
	float Held(double Now) const
	{
		if (!IsDown()) { return -1.f; }
		const float D = float(Now - DownAt);
		return D >= HoldThreshold * HoldScale ? D : -1.f;
	}

	/** Duration of the press; the tracker is idle afterwards. */
	float Release(double Now)
	{
		const float D = IsDown() ? float(Now - DownAt) : 0.f;
		DownAt = -1.0;
		return D;
	}

	/** Cancelled: the duration so far, never a completed hold. */
	float Cancel(double Now) { return Release(Now); }

private:
	double DownAt = -1.0;
};
