// design/gdd/reflections-and-black-glass.md: the mirror capture sits at the active view's reflection.
#include "Misc/AutomationTest.h"
#include "MirrorFollower.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FMirrorReflectViewTest, "LastSeenWell.Mirror.ReflectViewAcrossGlass",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FMirrorReflectViewTest::RunTest(const FString&)
{
	// Arrange: the bathroom glass at X 236.5 facing into the room (-X); a viewer 136.5 cm in front, looking at it
	const FVector Point(236.5, 70, 135), Normal(-1, 0, 0);
	FVector Loc;
	FRotator Rot;

	// Act
	AMirrorFollower::ReflectView(Point, Normal, FVector(100, 70, 140), FRotator(-5, 0, 0), Loc, Rot);

	// Assert: as far behind the glass, same height, looking back at it, same pitch
	TestTrue(TEXT("location mirrored"), Loc.Equals(FVector(373, 70, 140), 0.01));
	TestEqual(TEXT("yaw turned to face the glass"), FMath::Abs(FRotator::NormalizeAxis(Rot.Yaw)), 180.0, 0.01);
	TestEqual(TEXT("pitch kept"), Rot.Pitch, -5.0, 0.01);

	// Act: the prologue's ShotCamera yaw -10.5 reflects to 180 + 10.5 (as Scripts/mirror_capture.py placed it)
	AMirrorFollower::ReflectView(Point, Normal, FVector(32, 108, 142), FRotator(-2, -10.5, 0), Loc, Rot);
	TestEqual(TEXT("shot camera yaw"), FRotator::NormalizeAxis(Rot.Yaw), FRotator::NormalizeAxis(190.5), 0.01);
	TestEqual(TEXT("no roll from a level view"), Rot.Roll, 0.0, 0.01);
	return true;
}

#endif
