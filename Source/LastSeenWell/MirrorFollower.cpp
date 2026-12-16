#include "MirrorFollower.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/SceneCapture2D.h"
#include "GameFramework/PlayerController.h"

AMirrorFollower::AMirrorFollower()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;  // after the camera has moved this frame
}

void AMirrorFollower::ReflectView(const FVector& Point, const FVector& Normal, const FVector& ViewLoc, const FRotator& ViewRot,
	FVector& OutLoc, FRotator& OutRot)
{
	const FVector N = Normal.GetSafeNormal();
	auto Reflect = [&N](const FVector& V) { return V - 2.f * FVector::DotProduct(V, N) * N; };
	OutLoc = ViewLoc - 2.f * FVector::DotProduct(ViewLoc - Point, N) * N;
	const FRotationMatrix M(ViewRot);
	// reflected forward and up; the handedness flip this implies is undone by the material's flipped U
	OutRot = FRotationMatrix::MakeFromXZ(Reflect(M.GetUnitAxis(EAxis::X)), Reflect(M.GetUnitAxis(EAxis::Z))).Rotator();
}

void AMirrorFollower::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Capture) { return; }
	USceneCaptureComponent2D* C = Capture->GetCaptureComponent2D();
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const APlayerCameraManager* Cam = PC ? PC->PlayerCameraManager.Get() : nullptr;
	// Rendered recently AND the camera is in the room in front of the glass: the capture itself (and the street through
	// the walls) also count as "rendered", which kept a second full scene render running all evening.
	const FVector Eye = Cam ? Cam->GetCameraLocation() : FVector::ZeroVector;
	const bool bSeen = Cam && (!Glass || Glass->WasRecentlyRendered(0.2f)) && FVector::Dist(Eye, PlanePoint) < 800.f &&
		FVector::DotProduct(Eye - PlanePoint, PlaneNormal) > 0.f;
	C->bCaptureEveryFrame = bSeen;
	if (!bSeen) { return; }

	FVector Loc;
	FRotator Rot;
	ReflectView(PlanePoint, PlaneNormal, Cam->GetCameraLocation(), Cam->GetCameraRotation(), Loc, Rot);
	Capture->SetActorLocationAndRotation(Loc, Rot);
	C->FOVAngle = Cam->GetFOVAngle();
	C->bAlwaysPersistRenderingState = true;  // keeps last frame for temporal AA: without it her slump smears in the glass
	C->bEnableClipPlane = true;  // only the room side of the glass
	C->ClipPlaneBase = PlanePoint;
	C->ClipPlaneNormal = PlaneNormal.GetSafeNormal();
}
