#pragma once

#include "GameFramework/Actor.h"
#include "MirrorFollower.generated.h"

class ASceneCapture2D;

/**
 * Keeps a scene-capture mirror correct from whatever camera is active
 * (design/gdd/reflections-and-black-glass.md, decision 1: the mirror follows the active view). Each
 * frame the capture sits at the view's reflection across the glass plane with the view's FOV; the
 * mirror material samples it at the flipped screen position. It only captures while the glass is
 * on screen.
 */
UCLASS()
class AMirrorFollower : public AActor
{
	GENERATED_BODY()

public:
	AMirrorFollower();

	UPROPERTY(EditAnywhere, Category = "Mirror")
	TObjectPtr<ASceneCapture2D> Capture;

	/** The glass (its material samples Capture's render target). */
	UPROPERTY(EditAnywhere, Category = "Mirror")
	TObjectPtr<AActor> Glass;

	/** A point on the glass's front face. */
	UPROPERTY(EditAnywhere, Category = "Mirror")
	FVector PlanePoint = FVector::ZeroVector;

	/** The glass's normal, pointing into the room. */
	UPROPERTY(EditAnywhere, Category = "Mirror")
	FVector PlaneNormal = FVector(-1, 0, 0);

	/** Reflects a view across the plane (pure: used by tests). */
	static void ReflectView(const FVector& Point, const FVector& Normal, const FVector& ViewLoc, const FRotator& ViewRot,
		FVector& OutLoc, FRotator& OutRot);

	virtual void Tick(float DeltaSeconds) override;
};
