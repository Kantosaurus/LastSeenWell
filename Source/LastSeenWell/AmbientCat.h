#pragma once

#include "GameFramework/Actor.h"
#include "AmbientCat.generated.h"

class UStaticMeshComponent;

/**
 * The cat in the flat (design/gdd/ambient-npc-behaviour.md, decision 2026-11-08: a cat), greybox
 * built from engine shapes. It notices her, goes to wait by its bowl, eats when fed. It has no
 * part in the stroke: the director hides it then.
 */
UCLASS()
class AAmbientCat : public AActor
{
	GENERATED_BODY()

public:
	AAmbientCat();

	UPROPERTY(VisibleAnywhere, Category = "Cat") TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY(VisibleAnywhere, Category = "Cat") TObjectPtr<UStaticMeshComponent> Head;
	UPROPERTY(VisibleAnywhere, Category = "Cat") TObjectPtr<UStaticMeshComponent> EarL;
	UPROPERTY(VisibleAnywhere, Category = "Cat") TObjectPtr<UStaticMeshComponent> EarR;
	UPROPERTY(VisibleAnywhere, Category = "Cat") TObjectPtr<UStaticMeshComponent> Tail;
	/** The modelled cat (tools/blender/homegoods.py lsw_cat), placed by Scripts/model_handbuilt.py; with a mesh, the
	 *  shape-built parts above are hidden and this moves in their place. */
	UPROPERTY(VisibleAnywhere, Category = "Cat") TObjectPtr<UStaticMeshComponent> Model;

	/** Where it waits to be fed (in front of the bowl, facing it). */
	UPROPERTY(EditAnywhere, Category = "Cat") FVector BowlSpot = FVector::ZeroVector;

	/** ambient-npc-behaviour.md NoticeRadius (cat). */
	UPROPERTY(EditAnywhere, Category = "Cat", meta = (ClampMin = 100, ClampMax = 1200)) float NoticeRadius = 600.f;

	UPROPERTY(EditAnywhere, Category = "Cat", meta = (ClampMin = 20, ClampMax = 150)) float WalkSpeed = 60.f;

	/** Who it watches (the walking mother). */
	UPROPERTY(EditAnywhere, Category = "Cat") TObjectPtr<AActor> Watch;

	void Feed() { State = EState::Eat; StateTime = 0.f; }

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	enum class EState : uint8 { Idle, ToBowl, Wait, Eat };
	void Face(const FVector& Target, float DeltaSeconds, float Rate);
	EState State = EState::Idle;
	float StateTime = 0.f;
	FVector ModelAt = FVector::ZeroVector;
	FRotator ModelTurn = FRotator::ZeroRotator;
};
