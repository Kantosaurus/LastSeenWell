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
	const bool bSeen = !Glass || Glass->WasRecentlyRendered(0.2f);
	C->bCaptureEveryFrame = bSeen;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!bSeen || !PC || !PC->PlayerCameraManager) { return; }

	const APlayerCameraManager* Cam = PC->PlayerCameraManager;
	FVector Loc;
	FRotator Rot;
	ReflectView(PlanePoint, PlaneNormal, Cam->GetCameraLocation(), Cam->GetCameraRotation(), Loc, Rot);
	Capture->SetActorLocationAndRotation(Loc, Rot);
	C->FOVAngle = Cam->GetFOVAngle();
	C->bEnableClipPlane = true;  // only the room side of the glass
	C->ClipPlaneBase = PlanePoint;
	C->ClipPlaneNormal = PlaneNormal.GetSafeNormal();
}
