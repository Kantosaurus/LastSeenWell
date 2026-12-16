#include "LSWBodyAnim.h"

#include "Animation/AnimNodeBase.h"
#include "Animation/AnimSequence.h"
#include "Animation/BlendSpace.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/AnimationPoseData.h"
#include "BonePose.h"
#include "Components/ChildActorComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "LSWSound.h"

ULSWBodyAnim* ULSWBodyAnim::Install(USkeletalMeshComponent* Body)
{
	if (!Body) { return nullptr; }
	if (ULSWBodyAnim* Already = Cast<ULSWBodyAnim>(Body->GetAnimInstance())) { return Already; }
	UAnimSequence* Seq = Cast<UAnimSequence>(Body->AnimationData.AnimToPlay.Get());
	float At = Body->AnimationData.SavedPosition;
	if (UAnimSingleNodeInstance* Single = Body->GetSingleNodeInstance())
	{
		if (!Seq) { Seq = Cast<UAnimSequence>(Single->GetAnimationAsset()); }
		At = Single->GetCurrentTime();
	}
	Body->SetAnimInstanceClass(ULSWBodyAnim::StaticClass());
	ULSWBodyAnim* A = Cast<ULSWBodyAnim>(Body->GetAnimInstance());
	if (!A) { return nullptr; }
	A->Idle = Seq;
	A->Frame.Idle = Seq;
	A->Frame.IdleTime = At;
	A->NextBlink = FMath::FRandRange(0.5f, 4.f);
	return A;
}

void ULSWBodyAnim::Say(UAnimSequence* Face)
{
	Talk = Face;
	Frame.TalkTime = 0.f;
	Frame.TalkWeight = 0.f;
}

void ULSWBodyAnim::LookAt(const FVector& World, bool bInLook)
{
	if (!bHasLook) { LookWorld = World; }
	LookGoal = World;
	bHasLook = true;
	bLook = bInLook;
}

void ULSWBodyAnim::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	if (Idle) { Frame.IdleTime = FMath::Fmod(Frame.IdleTime + Dt, FMath::Max(0.01f, Idle->GetPlayLength())); }

	// a line's face: eased in over 80 ms and out over its last 150 ms
	if (Talk)
	{
		Frame.TalkTime += Dt;
		const float Length = Talk->GetPlayLength();
		Frame.TalkWeight = FMath::Clamp(FMath::Min(Frame.TalkTime / 0.08f, (Length - Frame.TalkTime) / 0.15f), 0.f, 1.f);
		if (Frame.TalkTime >= Length) { Talk = nullptr; Frame.TalkWeight = 0.f; }
	}
	Frame.Talk = Talk;

	// blinks every 2-5.5 s, 160 ms each (a line's bake carries its own, so these give way while it plays)
	if (BlinkClock >= 0.f)
	{
		BlinkClock += Dt;
		Frame.Blink = FMath::Sin(FMath::Clamp(BlinkClock / 0.16f, 0.f, 1.f) * PI);
		if (BlinkClock > 0.16f) { BlinkClock = -1.f; Frame.Blink = 0.f; }
	}
	else if ((NextBlink -= Dt) <= 0.f)
	{
		BlinkClock = 0.f;
		NextBlink = FMath::FRandRange(2.f, 5.5f);
	}
	Frame.Blink *= 1.f - Frame.TalkWeight;
	if (bAsleep) { Frame.Blink = 1.f; bLook = false; }

	// the head eases toward its point (a new speaker is a turn, not a snap)
	if (bHasLook) { LookWorld = FMath::VInterpTo(LookWorld, LookGoal, Dt, 3.5f); }
	Frame.LookWeight = FMath::FInterpTo(Frame.LookWeight, bLook ? 1.f : 0.f, Dt, 2.5f);
	if (const USkeletalMeshComponent* Mesh = GetSkelMeshComponent()) { Frame.LookAt = Mesh->GetComponentTransform().InverseTransformPosition(LookWorld); }
}

void FLSWBodyProxy::PreUpdate(UAnimInstance* Instance, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(Instance, DeltaSeconds);
	Frame = static_cast<ULSWBodyAnim*>(Instance)->Frame;
}

bool FLSWBodyProxy::Evaluate(FPoseContext& Output)
{
	if (Frame.Idle)
	{
		FAnimationPoseData Data(Output);
		Frame.Idle->GetAnimationPose(Data, FAnimExtractContext(double(Frame.IdleTime), false, {}, true));
	}
	else
	{
		Output.ResetToRefPose();
	}

	// the head toward the look point, shared down the neck and upper spine so it reads as a turn, not a swivel
	if (Frame.LookWeight > 0.01f)
	{
		const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
		static const FName Chain[] = {TEXT("spine_05"), TEXT("neck_01"), TEXT("neck_02"), TEXT("head")};
		static const float Share[] = {0.12f, 0.24f, 0.26f, 0.38f};
		FCompactPoseBoneIndex Index[4] = {FCompactPoseBoneIndex(INDEX_NONE), FCompactPoseBoneIndex(INDEX_NONE), FCompactPoseBoneIndex(INDEX_NONE), FCompactPoseBoneIndex(INDEX_NONE)};
		bool bChain = true;
		for (int32 I = 0; I < 4; ++I)
		{
			const int32 Mesh = Bones.GetPoseBoneIndexForBoneName(Chain[I]);
			if (Mesh != INDEX_NONE) { Index[I] = Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Mesh)); }
			bChain &= Index[I].IsValid();
		}
		if (bChain)
		{
			// where the face points, in the head's own frame: MetaHumans face +Y of the component in their reference pose
			FCompactPose Ref;
			Ref.SetBoneContainer(&Bones);
			Ref.ResetToRefPose();
			FCSPose<FCompactPose> RefCS;
			RefCS.InitPose(MoveTemp(Ref));
			const FVector Forward = RefCS.GetComponentSpaceTransform(Index[3]).GetRotation().UnrotateVector(FVector::YAxisVector);

			FCSPose<FCompactPose> CS;
			CS.InitPose(Output.Pose);
			const FTransform Head = CS.GetComponentSpaceTransform(Index[3]);
			const FVector Now = Head.GetRotation().RotateVector(Forward).GetSafeNormal();
			FVector Want = (Frame.LookAt - Head.GetLocation()).GetSafeNormal();
			// at most 20 degrees up or down from where the idle holds the head; behind the shoulder fades out
			const float Up = FMath::Clamp(FMath::Asin(Want.Z), FMath::Asin(Now.Z) - 0.35f, FMath::Asin(Now.Z) + 0.35f);
			const FVector Flat = FVector(Want.X, Want.Y, 0.f).GetSafeNormal();
			Want = Flat * FMath::Cos(Up) + FVector::UpVector * FMath::Sin(Up);
			const float Behind = FMath::Clamp((FVector::DotProduct(Now, Want) + 0.25f) / 0.45f, 0.f, 1.f);
			FVector Axis;
			float Angle;
			FQuat::FindBetweenNormals(Now, Want).ToAxisAndAngle(Axis, Angle);
			Angle = FMath::Min(Angle, FMath::DegreesToRadians(65.f)) * Frame.LookWeight * Behind;
			if (Angle > 0.001f)
			{
				for (int32 I = 0; I < 4; ++I)
				{
					FTransform T = CS.GetComponentSpaceTransform(Index[I]);
					T.SetRotation(FQuat(Axis, Angle * Share[I]) * T.GetRotation());
					const FBoneTransform Set(Index[I], T);
					CS.SafeSetCSBoneTransforms(MakeArrayView(&Set, 1));
				}
				FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CS), Output.Pose);
			}
		}
	}

	// the line's face, then blinks (the face copies these curves; RigLogic in its post-process moves the face)
	if (Frame.Talk && Frame.TalkWeight > 0.f)
	{
		FBlendedCurve Talk;
		Frame.Talk->EvaluateCurveData(Talk, FAnimExtractContext(double(Frame.TalkTime)));
		const float W = Frame.TalkWeight;
		Talk.ForEachElement([&Output, W](const UE::Anim::FCurveElement& E) { Output.Curve.Set(E.Name, E.Value * W); });
	}
	if (Frame.Blink > 0.f)
	{
		Output.Curve.Set(TEXT("CTRL_expressions_eyeBlinkL"), Frame.Blink);
		Output.Curve.Set(TEXT("CTRL_expressions_eyeBlinkR"), Frame.Blink);
	}
	return true;
}

// =============================================================================================
FString FLSWCast::Key(const FString& S)
{
	FString K;
	for (TCHAR C : S) { if (FChar::IsAlnum(C)) { K.AppendChar(FChar::ToUpper(C)); } }
	return K;
}

namespace
{
	USkeletalMeshComponent* BodyOf(const AActor* A)
	{
		if (!A) { return nullptr; }
		TInlineComponentArray<USkeletalMeshComponent*> Meshes(A);
		for (USkeletalMeshComponent* M : Meshes) { if (M->GetFName() == TEXT("Body")) { return M; } }
		TInlineComponentArray<UChildActorComponent*> Children(A);
		for (UChildActorComponent* C : Children) { if (USkeletalMeshComponent* M = BodyOf(C->GetChildActor())) { return M; } }
		return nullptr;
	}
}

FVector FLSWCast::HeadOf(const AActor* A)
{
	if (const USkeletalMeshComponent* B = BodyOf(A)) { return B->GetSocketLocation(TEXT("head")) + FVector(0, 0, 4); }
	return A ? A->GetActorLocation() + FVector(0, 0, 160) : FVector::ZeroVector;
}

void FLSWCast::Gather(UWorld* World, const AActor* Pov)
{
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		AActor* A = *It;
		if (A == Pov || A->GetParentActor()) { continue; }  // the POV and the walkers drive their own bodies
		const FString Class = A->GetClass()->GetName();
		if (!Class.StartsWith(TEXT("BP_"))) { continue; }
		USkeletalMeshComponent* Body = BodyOf(A);
		if (!Body || Body->GetAnimationMode() != EAnimationMode::AnimationSingleNode) { continue; }  // its instance may not exist yet
		FMember M;
		M.Actor = A;
		M.Anim = ULSWBodyAnim::Install(Body);
		if (M.Anim.IsValid() && A->Tags.Contains(TEXT("Asleep"))) { M.Anim->bAsleep = true; }
		M.Keys.Add(Key(Class.Mid(3).Replace(TEXT("_C"), TEXT(""))));
		for (const FName& Tag : A->Tags) { M.Keys.Add(Key(Tag.ToString())); }
		if (M.Keys[0] == TEXT("MUM")) { M.Keys.Add(TEXT("MAYA")); }  // Maya is played by the Mum MetaHuman (chapter_kit.cast_of)
		People.Add(M);
	}
	UE_LOG(LogTemp, Display, TEXT("cast: %d people animated"), People.Num());
}

const AActor* FLSWCast::Say(UWorld* World, const FText& Speaker, const FText& Text, AActor* Pov, const FString& PovName)
{
	const AActor* Before = Speaking.Get();
	const FString Who = Key(Speaker.ToString());
	if (Who.IsEmpty()) { return Before; }
	const APlayerController* PC = World->GetFirstPlayerController();
	const FVector View = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	const FMember* Best = nullptr;
	float BestRank = TNumericLimits<float>::Max();
	for (const FMember& M : People)
	{
		const AActor* A = M.Actor.Get();
		if (!A || A->IsHidden()) { continue; }
		if (!M.Keys.ContainsByPredicate([&Who](const FString& K) { return K.StartsWith(Who) || (K.Len() >= 3 && Who.StartsWith(K)); })) { continue; }
		const float Rank = FVector::Dist(A->GetActorLocation(), View);  // two of a name: the one nearest the camera
		if (Rank < BestRank) { BestRank = Rank; Best = &M; }
	}
	Speaking = nullptr;
	if (Best)
	{
		Speaking = Best->Actor;
		const FString Bake = LSWSound::VoiceKey(Speaker, Text).Mid(3);
		UAnimSequence* Face = Cast<UAnimSequence>(StaticLoadObject(UAnimSequence::StaticClass(), nullptr,
			*FString::Printf(TEXT("/Game/Voice/Face/fa_%s.fa_%s"), *Bake, *Bake), nullptr, LOAD_NoWarn | LOAD_Quiet));
		if (ULSWBodyAnim* Anim = Best->Anim.Get()) { Anim->Say(Face); }
	}
	else if (Pov && !PovName.IsEmpty() && Who.StartsWith(Key(PovName)))
	{
		Speaking = Pov;
	}
	LookAround(Pov);
	return Before;
}

/** Everyone visible within 9 m turns toward the speaker; the speaker toward the POV (or back to their idle). */
void FLSWCast::LookAround(const AActor* Pov) const
{
	const AActor* Talker = Speaking.Get();
	for (const FMember& M : People)
	{
		const AActor* A = M.Actor.Get();
		ULSWBodyAnim* Anim = M.Anim.Get();
		if (!A || !Anim) { continue; }
		const AActor* Target = A == Talker ? Pov : Talker;
		const bool bLook = Target && !A->IsHidden() && !Target->IsHidden() && FVector::Dist(A->GetActorLocation(), Target->GetActorLocation()) < 900.f;
		Anim->LookAt(bLook ? HeadOf(Target) : HeadOf(A) + A->GetActorForwardVector() * 100.f, bLook);
	}
}

float LSWDriveWalk(USkeletalMeshComponent* Body, float Speed)
{
	UAnimSingleNodeInstance* Node = Body ? Body->GetSingleNodeInstance() : nullptr;
	const UBlendSpace* BS = Node ? Cast<UBlendSpace>(Node->GetAnimationAsset()) : nullptr;
	if (!BS) { return 72.f; }
	// The template's walk is brisk: 300 cm/s, 112 cm steps at 160 a minute (its root motion and planted foot agree). Driven at
	// 110 cm/s it played a third of each step at full cadence, a wind-up shuffle. So the cadence slows with the ground speed,
	// down to 0.65 (about 104 steps a minute, a stroll), and below that the steps shorten, blending toward the idle.
	static float Axis = 300.f, Stride = 0.f, Pace = 0.f, Steps = 2.f;  // ponytail: one blend space for everyone, measured once a run
	if (Pace <= 0.f)
	{
		const FBlendSample* Walk = nullptr;
		for (const FBlendSample& S : BS->GetBlendSamples())
		{
			if (FMath::Abs(S.SampleValue.X) < 1.0 && S.SampleValue.Y > 1.0 && S.Animation && (!Walk || S.SampleValue.Y < Walk->SampleValue.Y)) { Walk = &S; }
		}
		if (Walk)
		{
			const double Length = FMath::Max(Walk->Animation->GetPlayLength(), 0.01);
			Axis = float(Walk->SampleValue.Y);
			Stride = float(Walk->Animation->ExtractRootMotionFromRange(0.0, Length, FAnimExtractContext()).GetTranslation().Size2D());
			Pace = float(Stride / Length * Walk->RateScale);
			Steps = float(FMath::Max(2, Walk->Animation->AuthoredSyncMarkers.Num()));  // a marker a footfall: this clip holds two cycles
		}
		if (Pace < 60.f) { Stride = 150.f; Pace = 140.f; }  // ponytail: an in-place clip has no root motion to measure; a typical walk
		UE_LOGF(LogTemp, Log, "LSWWalk axis=%.0f stride=%.0f pace=%.0f steps=%.0f", Axis, Stride, Pace, Steps);
	}
	const float Rate = FMath::Clamp(Speed / Pace, 0.65f, 1.4f);
	const float Weight = FMath::Clamp(Speed / (Rate * Pace), 0.f, 1.f);
	Node->SetBlendSpacePosition(FVector(0, Weight * Axis, 0));
	Node->SetPlayRate(Weight > 0.05f ? Rate : 1.f);
	return FMath::Max(20.f, Stride * Weight / Steps);
}
