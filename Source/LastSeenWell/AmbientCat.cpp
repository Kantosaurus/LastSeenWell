#include "AmbientCat.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

AAmbientCat::AAmbientCat()
{
	PrimaryActorTick.bCanEverTick = true;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cone(TEXT("/Engine/BasicShapes/Cone.Cone"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));

	auto Part = [this](const TCHAR* Name, UStaticMesh* Mesh, const FVector& Loc, const FRotator& Rot, const FVector& Scale)
	{
		UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		C->SetStaticMesh(Mesh);
		C->SetRelativeLocation(Loc);
		C->SetRelativeRotation(Rot);
		C->SetRelativeScale3D(Scale);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetMobility(EComponentMobility::Movable);
		return C;
	};
	// a sitting-height cat, ~45 cm nose to rump, facing +X; shapes are 100 cm at scale 1
	// parts hang off an unscaled root so the body's squash does not stretch the head
	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Root->SetMobility(EComponentMobility::Movable);
	RootComponent = Root;
	Body = Part(TEXT("Body"), Sphere.Object, FVector(0, 0, 14), FRotator::ZeroRotator, FVector(0.40f, 0.20f, 0.20f));
	Head = Part(TEXT("Head"), Sphere.Object, FVector(22, 0, 24), FRotator::ZeroRotator, FVector(0.13f, 0.13f, 0.12f));
	EarL = Part(TEXT("EarL"), Cone.Object, FVector(23, -4, 31), FRotator(0, 0, -15), FVector(0.04f, 0.04f, 0.05f));
	EarR = Part(TEXT("EarR"), Cone.Object, FVector(23, 4, 31), FRotator(0, 0, 15), FVector(0.04f, 0.04f, 0.05f));
	Tail = Part(TEXT("Tail"), Cylinder.Object, FVector(-26, 0, 22), FRotator(-55, 0, 0), FVector(0.025f, 0.025f, 0.30f));
	for (UStaticMeshComponent* C : {Body.Get(), Head.Get(), EarL.Get(), EarR.Get(), Tail.Get()}) { C->SetupAttachment(Root); }
	Model = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Model"));
	Model->SetupAttachment(Root);
	Model->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Model->SetMobility(EComponentMobility::Movable);
}

void AAmbientCat::BeginPlay()
{
	Super::BeginPlay();
	if (Model->GetStaticMesh())
	{
		for (UStaticMeshComponent* C : {Body.Get(), Head.Get(), EarL.Get(), EarR.Get(), Tail.Get()}) { C->SetVisibility(false); }
		ModelAt = Model->GetRelativeLocation();
		ModelTurn = Model->GetRelativeRotation();
	}
}

void AAmbientCat::Face(const FVector& Target, float DeltaSeconds, float Rate)
{
	const FVector To = (Target - GetActorLocation()).GetSafeNormal2D();
	if (To.IsNearlyZero()) { return; }
	SetActorRotation(FMath::RInterpTo(GetActorRotation(), To.Rotation(), DeltaSeconds, Rate));
}

void AAmbientCat::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (IsHidden()) { return; }
	StateTime += DeltaSeconds;
	const FVector Her = Watch ? Watch->GetActorLocation() : GetActorLocation();
	const bool bNoticed = Watch && FVector::Dist2D(Her, GetActorLocation()) <= NoticeRadius;

	switch (State)
	{
	case EState::Idle:
		if (bNoticed) { Face(Her, DeltaSeconds, 2.f); }
		if (bNoticed && StateTime > 1.5f) { State = EState::ToBowl; StateTime = 0.f; }  // she's home: supper
		break;
	case EState::ToBowl:
	{
		const FVector To = BowlSpot - GetActorLocation();
		if (To.Size2D() < 4.f) { State = EState::Wait; StateTime = 0.f; break; }
		Face(BowlSpot, DeltaSeconds, 5.f);
		SetActorLocation(GetActorLocation() + To.GetSafeNormal2D() * FMath::Min(WalkSpeed * DeltaSeconds, To.Size2D()));
		Body->SetRelativeLocation(FVector(0, 0, 14 + 1.5f * FMath::Abs(FMath::Sin(StateTime * 9.f))));  // a trot
		Model->SetRelativeLocation(ModelAt + FVector(0, 0, 1.5f * FMath::Abs(FMath::Sin(StateTime * 9.f))));
		break;
	}
	case EState::Wait:
		Face(Her, DeltaSeconds, 2.f);  // waits by the bowl, watching her
		Tail->SetRelativeRotation(FRotator(-55, 20 * FMath::Sin(StateTime * 2.f), 0));
		Model->SetRelativeLocation(ModelAt);
		break;
	case EState::Eat:
		Face(BowlSpot + GetActorForwardVector() * 30, DeltaSeconds, 3.f);
		Head->SetRelativeLocation(FVector(26, 0, 12 + 3 * FMath::Sin(StateTime * 6.f)));  // head down in the bowl
		Model->SetRelativeLocation(ModelAt);
		Model->SetRelativeRotation(ModelTurn);
		Model->AddLocalRotation(FRotator(0, 0, -3.f - 2.f * FMath::Sin(StateTime * 6.f)));  // nose down in the bowl
		break;
	}
}
