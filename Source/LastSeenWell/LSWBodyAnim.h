#pragma once

#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "LSWBodyAnim.generated.h"

class UAnimSequence;

/** What the game thread hands the evaluation each frame (copied in PreUpdate, read on a worker thread). */
struct FLSWBodyFrame
{
	const UAnimSequence* Idle = nullptr;
	float IdleTime = 0.f;
	const UAnimSequence* Talk = nullptr;  // a speech-to-face bake (Scripts/bake_lipsync.py): curves only
	float TalkTime = 0.f, TalkWeight = 0.f;
	FVector LookAt = FVector::ZeroVector;  // component space
	float LookWeight = 0.f;
	float Blink = 0.f;
};

struct FLSWBodyProxy : public FAnimInstanceProxy
{
	FLSWBodyProxy() = default;
	explicit FLSWBodyProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}
	FLSWBodyFrame Frame;
	virtual void PreUpdate(UAnimInstance* Instance, float DeltaSeconds) override;
	virtual bool Evaluate(FPoseContext& Output) override;
};

/**
 * A story MetaHuman's body (design/gdd/characters.md): the idle it was placed with, its head turned toward whoever is
 * speaking, blinks, and while it speaks the face curves of that line. The face copies this pose and its curves
 * (ABP_Face: CopyPoseFromMesh, curves on) and RigLogic in the face's post-process turns CTRL_expressions_* into the face.
 * Replaces the single-node idle the chapter builder gives each person (chapter_kit.spawn_cast); installed by AStoryChapter.
 */
UCLASS(Transient, NotBlueprintable)
class ULSWBodyAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	/** Takes over Body from its single-node idle, keeping that idle and where it was in it. Returns the instance, or null. */
	static ULSWBodyAnim* Install(USkeletalMeshComponent* Body);

	/** Plays a line's face curves from the start (null: stop talking). */
	void Say(UAnimSequence* Face);
	bool IsTalking() const { return Talk != nullptr; }
	/** Turns the head toward a world point (eased); bLook false lets it return to the idle. */
	void LookAt(const FVector& World, bool bLook);

	/** Unconscious (an actor tagged "Asleep", chapter_kit pose="lie"): eyes shut, no turning toward a speaker. */
	bool bAsleep = false;

	UPROPERTY(Transient) TObjectPtr<UAnimSequence> Idle;
	UPROPERTY(Transient) TObjectPtr<UAnimSequence> Talk;

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FLSWBodyProxy(this); }
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) override { delete Proxy; }
	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

private:
	friend struct FLSWBodyProxy;
	FLSWBodyFrame Frame;
	FVector LookWorld = FVector::ZeroVector, LookGoal = FVector::ZeroVector;
	bool bLook = false, bHasLook = false;
	float NextBlink = 2.f, BlinkClock = -1.f;
};

/**
 * A level's story MetaHumans (spawned by chapter_kit.spawn_cast as BP_<Name>, tagged with their builder label). Each gets
 * ULSWBodyAnim; a spoken line finds its speaker by name or tag and plays the line's face bake, and everyone near turns to them.
 */
struct FLSWCast
{
	struct FMember { TWeakObjectPtr<AActor> Actor; TWeakObjectPtr<ULSWBodyAnim> Anim; TArray<FString> Keys; };
	TArray<FMember> People;
	TWeakObjectPtr<AActor> Speaking;  // the last line's speaker (Pov when the point-of-view character speaks); null: nobody seen

	void Gather(UWorld* World, const AActor* Pov);
	/** Animates a line. Returns who spoke before it. PovName: the point-of-view character's speaker name. */
	const AActor* Say(UWorld* World, const FText& Speaker, const FText& Text, AActor* Pov, const FString& PovName);
	void LookAround(const AActor* Pov) const;
	/** Upper case letters and digits only: "Claire Doyle" and "ClaireOffice" both start "CLAIRE". */
	static FString Key(const FString& S);
	static FVector HeadOf(const AActor* A);
};

/**
 * Drives a walk on a single-node BS_Idle_Walk_Run (the player, passers-by) at Speed (cm/s) without skating, and returns
 * the length of one step (cm), so footsteps land with the feet.
 */
float LSWDriveWalk(USkeletalMeshComponent* Body, float Speed);
