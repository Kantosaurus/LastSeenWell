// Automation specs for design/gdd/input.md: mode routing (Core Rules 2–5, Edge Cases) and the
// Use hold timing (Rule 6, Formula 4). Plain C++ under test: no world, injected clock.
#include "Misc/AutomationTest.h"
#include "InputModes.h"

#if WITH_DEV_AUTOMATION_TESTS

BEGIN_DEFINE_SPEC(FInputModesSpec, "LastSeenWell.Input.Modes", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
END_DEFINE_SPEC(FInputModesSpec)

void FInputModesSpec::Define()
{
	It("starts in Watch until a beat hands control (Edge Cases: no request)", [this]
	{
		FInputModeRouter R;
		TestEqual("mode", R.GetMode(), EInputMode::Watch);
		TestFalse("no movement", R.AllowsMoveAndLook());
	});

	It("ignores and warns on a non-sequence request during Watch (AC 11)", [this]
	{
		FInputModeRouter R;
		TestFalse("Choice refused", R.Request(EInputMode::Choice, EModeRequester::Dialogue));
		TestEqual("still Watch", R.GetMode(), EInputMode::Watch);
		TestEqual("one warning", R.GetWarnings(), 1);
		TestTrue("sequence ends Watch", R.Request(EInputMode::Explore, EModeRequester::ScriptedSequences));
		TestEqual("Explore", R.GetMode(), EInputMode::Explore);
	});

	It("opens Menu over any mode and returns to the mode underneath (AC 12)", [this]
	{
		FInputModeRouter R;
		R.Request(EInputMode::Explore, EModeRequester::ScriptedSequences);
		R.Request(EInputMode::Typing, EModeRequester::SmallHands);
		R.Request(EInputMode::Menu, EModeRequester::Menus);
		TestEqual("Menu on top", R.GetMode(), EInputMode::Menu);
		R.Request(EInputMode::Hands, EModeRequester::SmallHands);  // a request under the menu replaces the remembered mode
		TestEqual("still Menu", R.GetMode(), EInputMode::Menu);
		R.CloseMenu();
		TestEqual("remembered mode replaced", R.GetMode(), EInputMode::Hands);
	});

	It("lets only Explore move and look; Use is live in Explore, Hands and Choice (Rule 1)", [this]
	{
		FInputModeRouter R;
		R.Request(EInputMode::Explore, EModeRequester::ScriptedSequences);
		TestTrue("Explore moves", R.AllowsMoveAndLook());
		R.Request(EInputMode::Hands, EModeRequester::SmallHands);
		TestFalse("Hands does not move", R.AllowsMoveAndLook());
		TestTrue("Hands uses", R.AllowsUse());
		R.Request(EInputMode::Watch, EModeRequester::ScriptedSequences);
		TestFalse("Watch does not use", R.AllowsUse());
	});

	It("orders same-frame requests Menu > Watch > Choice > Typing = Hands > Explore", [this]
	{
		TestTrue("Menu over Watch", FInputModeRouter::Priority(EInputMode::Menu) > FInputModeRouter::Priority(EInputMode::Watch));
		TestTrue("Watch over Choice", FInputModeRouter::Priority(EInputMode::Watch) > FInputModeRouter::Priority(EInputMode::Choice));
		TestTrue("Choice over Hands", FInputModeRouter::Priority(EInputMode::Choice) > FInputModeRouter::Priority(EInputMode::Hands));
		TestEqual("Typing = Hands", FInputModeRouter::Priority(EInputMode::Typing), FInputModeRouter::Priority(EInputMode::Hands));
		TestTrue("Hands over Explore", FInputModeRouter::Priority(EInputMode::Hands) > FInputModeRouter::Priority(EInputMode::Explore));
	});
}

BEGIN_DEFINE_SPEC(FHoldTrackerSpec, "LastSeenWell.Input.Hold", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
END_DEFINE_SPEC(FHoldTrackerSpec)

void FHoldTrackerSpec::Define()
{
	It("reports Held only from the threshold and Released with the whole duration (AC 2, 19)", [this]
	{
		FHoldTracker H;  // threshold 0.35 s
		H.Press(10.0);
		TestTrue("under threshold: no Held", H.Held(10.349) < 0.f);
		TestEqual("at threshold: Held", H.Held(10.35), 0.35f, 1e-4f);
		TestEqual("later", H.Held(10.6), 0.6f, 1e-4f);
		TestEqual("released carries 0.60", H.Release(10.6), 0.6f, 1e-4f);
		TestFalse("idle after release", H.IsDown());
	});

	It("never reports Held for a quick tap (AC 19)", [this]
	{
		FHoldTracker H;
		H.Press(0.0);
		TestTrue("no Held at 0.349", H.Held(0.349) < 0.f);
		TestEqual("released 0.349", H.Release(0.349), 0.349f, 1e-4f);
	});

	It("scales the threshold for accessibility (Formula 4: 0.35 x 1.5 = 0.525)", [this]
	{
		FHoldTracker H;
		H.HoldScale = 1.5f;
		H.Press(0.0);
		TestTrue("no Held at 0.52", H.Held(0.52) < 0.f);
		TestTrue("Held at 0.525", H.Held(0.525) >= 0.f);
	});

	It("cancels with the duration so far and goes idle (Rule 5)", [this]
	{
		FHoldTracker H;
		H.Press(1.0);
		TestEqual("cancelled 0.5", H.Cancel(1.5), 0.5f, 1e-4f);
		TestFalse("idle", H.IsDown());
		TestTrue("no Held after cancel", H.Held(2.0) < 0.f);
	});
}

#endif
