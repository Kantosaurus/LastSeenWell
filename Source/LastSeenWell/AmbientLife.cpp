#include "AmbientLife.h"

#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/BlendSpace.h"
#include "Components/ChildActorComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

AAmbientWalker::AAmbientWalker()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	MetaHuman = CreateDefaultSubobject<UChildActorComponent>(TEXT("MetaHuman"));
	MetaHuman->SetupAttachment(RootComponent);
	static ConstructorHelpers::FObjectFinder<UBlendSpace> BS(TEXT("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run.BS_Idle_Walk_Run"));
	Locomotion = BS.Object;
}

void AAmbientWalker::BeginPlay()
{
	if (MetaHumanClass && MetaHuman->GetChildActorClass() != MetaHumanClass) { MetaHuman->SetChildActorClass(MetaHumanClass); }
	Super::BeginPlay();
	if (AActor* Child = MetaHuman->GetChildActor())
	{
		TArray<UPrimitiveComponent*> Parts;
		Child->GetComponents(Parts);
		for (UPrimitiveComponent* P : Parts)
		{
			P->SetCollisionEnabled(ECollisionEnabled::NoCollision);  // never in the player's way
			if (P->GetFName() == TEXT("Body")) { Body = Cast<USkeletalMeshComponent>(P); }
		}
	}
	if (Body && Locomotion) { Body->PlayAnimation(Locomotion, true); }
	Waited = Pause * 0.5f;  // not everyone sets off at once
}

void AAmbientWalker::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Points.Num() == 0 || IsHidden()) { return; }
	const FVector Here = GetActorLocation();
	FVector Target = Points[Next];
	Target.Z = Here.Z;
	const FVector To = Target - Here;
	float Want = 0.f;
	if (To.Size2D() < 10.f)
	{
		Waited += DeltaSeconds;
		if (Waited >= Pause) { Waited = 0.f; Next = (Next + 1) % Points.Num(); }
	}
	else
	{
		Want = Speed;
		// the mesh faces +Y, so the actor turns 90° less than the way it walks
		const FRotator Face(0, To.Rotation().Yaw - 90.f, 0);
		SetActorRotation(FMath::RInterpTo(GetActorRotation(), Face, DeltaSeconds, 5.f));
	}
	CurrentSpeed = FMath::FInterpTo(CurrentSpeed, Want, DeltaSeconds, 3.f);
	if (Want > 0.f) { SetActorLocation(Here + To.GetSafeNormal2D() * FMath::Min(CurrentSpeed * DeltaSeconds, To.Size2D())); }
	if (UAnimSingleNodeInstance* Node = Body ? Body->GetSingleNodeInstance() : nullptr) { Node->SetBlendSpacePosition(FVector(0, CurrentSpeed, 0)); }
}

// ---------------------------------------------------------------------------------------------
AAmbientMotion::AAmbientMotion()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCanEverAffectNavigation(false);
}

void AAmbientMotion::BeginPlay()
{
	Super::BeginPlay();
	Start = GetActorLocation();
	StartRot = GetActorRotation();
	HopFrom = HopTo = Start;
	Clock = -Phase;
	if (Mode != EAmbientMotionKind::Pass)
	{
		// laundry or a fan she walks past stays in front of the camera, never fills the lens (Ch03's blue laundry did)
		Mesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		Mesh->SetCollisionResponseToAllChannels(ECR_Ignore);
		Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
	}
	if (Light) { if (ULightComponent* L = Light->FindComponentByClass<ULightComponent>()) { BaseIntensity = L->Intensity; } }
}

void AAmbientMotion::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;
	if (Clock < 0.f) { return; }
	switch (Mode)
	{
	case EAmbientMotionKind::Rotate:
		AddActorLocalRotation(FRotator(0, Rate * DeltaSeconds, 0));
		break;
	case EAmbientMotionKind::Pass:
	{
		// travel, stopping halfway for Dwell; unseen for Gap; again
		const float Cycle = Period + Dwell + Gap;
		const float T = FMath::Fmod(Clock, Cycle);
		const float Half = Period * 0.5f;
		float Along;
		if (T < Half) { Along = 0.5f * FMath::InterpEaseOut(0.f, 1.f, T / Half, 2.f); }
		else if (T < Half + Dwell) { Along = 0.5f; }
		else if (T < Period + Dwell) { Along = 0.5f + 0.5f * FMath::InterpEaseIn(0.f, 1.f, (T - Half - Dwell) / Half, 2.f); }
		else { Along = 1.f; }
		SetActorLocation(Start + Offset * Along);
		SetActorHiddenInGame(T >= Period + Dwell);  // gone round the corner
		break;
	}
	case EAmbientMotionKind::Peck:
	{
		HopClock += DeltaSeconds;
		const float HopEvery = 60.f / FMath::Max(Rate, 1.f);
		if (HopClock >= HopEvery)
		{
			HopClock = 0.f;
			HopFrom = GetActorLocation();
			HopTo = Start + FVector(Random.FRandRange(-60, 60), Random.FRandRange(-60, 60), 0);
			SetActorRotation(FRotator(0, (HopTo - HopFrom).Rotation().Yaw, 0));
		}
		const float A = FMath::Clamp(HopClock / 0.25f, 0.f, 1.f);  // a quick hop, then pecking
		const FVector P = FMath::Lerp(HopFrom, HopTo, A) + FVector(0, 0, 6.f * FMath::Sin(A * PI));
		SetActorLocation(P);
		SetActorRotation(FRotator(A >= 1.f ? -25.f * FMath::Max(0.f, FMath::Sin(Clock * 9.f)) : 0.f, GetActorRotation().Yaw, 0));
		break;
	}
	case EAmbientMotionKind::Flicker:
		if (Light && BaseIntensity >= 0.f)
		{
			if (ULightComponent* L = Light->FindComponentByClass<ULightComponent>())
			{
				const bool bDip = FMath::Frac(Clock * Rate * 0.13f) < 0.06f;  // mostly steady, now and then a stutter
				L->SetIntensity(BaseIntensity * (bDip ? Random.FRandRange(0.2f, 0.6f) : 1.f));
			}
		}
		break;
	case EAmbientMotionKind::Sway:
		SetActorRotation(StartRot + FRotator(0, 0, 4.f * FMath::Sin(Clock * 2.f * PI * Rate / 60.f)));
		break;
	}
}
