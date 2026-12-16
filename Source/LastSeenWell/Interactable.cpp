#include "Interactable.h"

#include "Components/LightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "LSWSound.h"
#include "TimerManager.h"

AInteractable::AInteractable()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);  // small things she uses never stand in her way
	Mesh->SetCanEverAffectNavigation(false);
}

void AInteractable::BeginPlay()
{
	Super::BeginPlay();
	if (IsHidden()) { SetActorHiddenInGame(true); }  // hidden in the level: its attached model starts hidden too
}

void AInteractable::SetActorHiddenInGame(bool bNewHidden)
{
	Super::SetActorHiddenInGame(bNewHidden);
	TArray<AActor*> Kids;
	GetAttachedActors(Kids, true, true);
	for (AActor* K : Kids) { K->SetActorHiddenInGame(bNewHidden); }
}

void AInteractable::Use()
{
	if (!IsUsable()) { return; }
	bUsed = true;
	if (UseSound) { UGameplayStatics::PlaySoundAtLocation(this, UseSound, GetActorLocation(), 0.8f); }
	else if (!bSilent) { LSWSound::PlayAt(this, TEXT("sfx_use"), GetActorLocation(), 0.45f); }
	for (AActor* A : ShowOnUse) { if (A) { A->SetActorHiddenInGame(false); } }
	for (AActor* A : HideOnUse) { if (A) { A->SetActorHiddenInGame(true); } }

	for (AActor* A : ToggleOnUse)
	{
		if (!A) { continue; }
		TArray<ULightComponent*> Lights;
		A->GetComponents(Lights);
		if (Lights.Num() > 0) { for (ULightComponent* L : Lights) { L->SetVisibility(!L->IsVisible()); } }
		else { A->SetActorHiddenInGame(!A->IsHidden()); }
	}

	AActor* Target = EffectTarget ? EffectTarget.Get() : this;
	if (!UsedRotation.IsNearlyZero())
	{
		if (!bHaveBaseRot) { BaseRot = Target->GetActorRotation(); bHaveBaseRot = true; }
		bOpen = !bOpen;
		RotFrom = Target->GetActorRotation();
		RotTo = bOpen ? (BaseRot + UsedRotation) : BaseRot;
		bRotating = true;
		EffectFrom = Target->GetActorLocation();
		EffectScaleFrom = Target->GetActorScale3D();
		EffectClock = 0.f;
	}
	else if (!UsedOffset.IsNearlyZero() || !UsedScale.IsNearlyZero())
	{
		EffectFrom = Target->GetActorLocation();
		EffectScaleFrom = Target->GetActorScale3D();
		EffectClock = 0.f;
	}

	if (EnableOnUse.Num() > 0)
	{
		auto Enable = [Weak = TWeakObjectPtr<AInteractable>(this)]
		{
			if (!Weak.IsValid()) { return; }
			for (AInteractable* I : Weak->EnableOnUse) { if (I) { I->bEnabled = true; } }
		};
		if (EnableDelay > 0.f)
		{
			FTimerHandle Handle;
			GetWorldTimerManager().SetTimer(Handle, FTimerDelegate::CreateLambda(Enable), EnableDelay, false);
		}
		else
		{
			Enable();
		}
	}
	OnUsed.Broadcast(this);
}

void AInteractable::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (EffectClock < 0.f) { return; }
	EffectClock += DeltaSeconds;
	const float T = FMath::SmoothStep(0.f, 1.f, FMath::Min(EffectClock / FMath::Max(EffectTime, 0.01f), 1.f));
	AActor* Target = EffectTarget ? EffectTarget.Get() : this;
	if (bRotating) { Target->SetActorRotation(FQuat::Slerp(RotFrom.Quaternion(), RotTo.Quaternion(), T)); }
	else { Target->SetActorLocation(EffectFrom + UsedOffset * T); }
	if (!UsedScale.IsNearlyZero()) { Target->SetActorScale3D(FMath::Lerp(EffectScaleFrom, UsedScale, T)); }
	if (T >= 1.f) { EffectClock = -1.f; bRotating = false; }
}
