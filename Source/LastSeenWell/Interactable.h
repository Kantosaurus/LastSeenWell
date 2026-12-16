#pragma once

#include "GameFramework/Actor.h"
#include "Interactable.generated.h"

class UStaticMeshComponent;
class AInteractable;

DECLARE_MULTICAST_DELEGATE_OneParam(FOnInteractableUsed, AInteractable*);

/**
 * Something she can use with the context key (design/gdd/exploration-and-interaction.md) — an Act
 * (one press) or a small-hands hold verb (design/gdd/small-hands-interactions.md). It keeps no
 * story state: it reports "used" and the director records the fact. What visibly changes on use
 * is data: actors to show or hide, and a move/scale of EffectTarget over EffectTime.
 */
UCLASS()
class AInteractable : public AActor
{
	GENERATED_BODY()

public:
	AInteractable();

	UPROPERTY(VisibleAnywhere, Category = "Interactable")
	TObjectPtr<UStaticMeshComponent> Mesh;

	/** The prompt's verb ("Give food", "Put the kettle on"). */
	UPROPERTY(EditAnywhere, Category = "Interactable")
	FText Verb;

	/** 0 = an Act on press; otherwise hold Use this long (seconds) to complete the verb. */
	UPROPERTY(EditAnywhere, Category = "Interactable", meta = (ClampMin = 0, ClampMax = 6))
	float HoldTime = 0.f;

	/** Off until something enables it (the pour waits for the kettle). */
	UPROPERTY(EditAnywhere, Category = "Interactable")
	bool bEnabled = true;

	/** Can be used again after completing (most evening objects are once only). */
	UPROPERTY(EditAnywhere, Category = "Interactable")
	bool bRepeatable = false;

	/** Recorded by the director when this completes, e.g. scene.Prologue.FoodGiven. */
	UPROPERTY(EditAnywhere, Category = "Interactable")
	FName Fact;

	/** Where the prompt sits and what she must be near, if not the actor's origin. */
	UPROPERTY(EditAnywhere, Category = "Interactable")
	FVector PromptOffset = FVector(0, 0, 20);

	/** Overrides Exploration's UseRadius (120 cm) for this object; 0 = default. */
	UPROPERTY(EditAnywhere, Category = "Interactable")
	float UseRadiusOverride = 0.f;

	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	TArray<TObjectPtr<AActor>> ShowOnUse;

	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	TArray<TObjectPtr<AActor>> HideOnUse;

	/** Enabled EnableDelay seconds after this is used (the kettle boils, then the pour). */
	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	TArray<TObjectPtr<AInteractable>> EnableOnUse;

	UPROPERTY(EditAnywhere, Category = "Interactable|On Use", meta = (ClampMin = 0, ClampMax = 60))
	float EnableDelay = 0.f;

	/** Moved by UsedOffset and scaled to UsedScale over EffectTime (defaults to this actor). */
	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	TObjectPtr<AActor> EffectTarget;

	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	FVector UsedOffset = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	FVector UsedScale = FVector::ZeroVector;  // zero = unchanged

	UPROPERTY(EditAnywhere, Category = "Interactable|On Use", meta = (ClampMin = 0, ClampMax = 20))
	float EffectTime = 0.6f;

	/** Looking at things: shown as a short aside when she uses it (pair with bRepeatable). */
	UPROPERTY(EditAnywhere, Category = "Interactable")
	FText ExamineLine;

	/** A door or a lid: turns EffectTarget by this; using it again turns it back. */
	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	FRotator UsedRotation = FRotator::ZeroRotator;

	/** Switched each use: lights on/off, anything else shown/hidden (a light switch, a TV). */
	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	TArray<TObjectPtr<AActor>> ToggleOnUse;

	/** Heard where it is used (none: a soft touch). */
	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	TObjectPtr<class USoundBase> UseSound;

	/** Nothing to hear (listening, walking on, keeping still): not even the soft touch. */
	UPROPERTY(EditAnywhere, Category = "Interactable|On Use")
	bool bSilent = false;

	bool IsUsable() const { return bEnabled && (bRepeatable || !bUsed); }
	bool WasUsed() const { return bUsed; }
	FVector GetPromptLocation() const { return GetActorLocation() + PromptOffset; }

	/** Completes the verb: effects run, EnableOnUse is scheduled, OnUsed fires. */
	void Use();

	/** Progress of a hold in progress, 0..1 (drives the object's own response while held). */
	void SetHoldProgress(float Progress) { HoldProgress = Progress; }

	FOnInteractableUsed OnUsed;

	virtual void Tick(float DeltaSeconds) override;

	/** Hides or shows what is attached too: a model in parts rides on its Interactable (chapter_kit). */
	virtual void SetActorHiddenInGame(bool bNewHidden) override;

protected:
	virtual void BeginPlay() override;

private:
	bool bUsed = false;
	float HoldProgress = 0.f;
	float EffectClock = -1.f;
	FVector EffectFrom, EffectScaleFrom;
	bool bOpen = false;
	bool bRotating = false;
	FRotator RotFrom, RotTo, BaseRot;
	bool bHaveBaseRot = false;
};
