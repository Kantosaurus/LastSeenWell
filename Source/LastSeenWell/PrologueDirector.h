#pragma once

#include "GameFramework/Actor.h"
#include "SPhone.h"
#include "PrologueDirector.generated.h"

class ACameraActor;
class ASceneCapture2D;
class ULevelSequence;
class ULevelSequencePlayer;
class ULightComponent;
class USkeletalMeshComponent;
class UTextureRenderTarget2D;

/**
 * Runs the "21:52" prologue: the self-typing phone overlay, her droop as the message types,
 * the slump off the bath edge, the phone on the floor going to black glass.
 * Spec: design/quick-specs/prologue-stroke-sequence-2026-11-08.md
 */
UCLASS()
class APrologueDirector : public AActor
{
	GENERATED_BODY()

public:
	APrologueDirector();

	/** The mirror shot. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<ACameraActor> Camera;

	/** Used instead of Camera when launched with -PrologueDebugCam (a close look at her face). */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<ACameraActor> DebugCamera;

	/** Looks down at the phone where it lands; cut to after the slump. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<ACameraActor> FloorCamera;

	/** Frames 0..DroopEndFrame: her pose and the droop (scrubbed as she types). Then the slump (played). */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<ULevelSequence> DroopSequence;

	UPROPERTY(EditAnywhere, Category = "Prologue")
	int32 DroopEndFrame = 100;

	/** Looks up from where the phone lands; captured once onto the black glass. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<ASceneCapture2D> GlassCapture;

	/** Rhea's mother (the MetaHuman Blueprint); the phone goes between her hands. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<AActor> Mum;

	/** The 3D phone (movable). */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<AActor> Phone;

	/** The phone screen's light on her face; follows the phone. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	TObjectPtr<AActor> PhoneLight;

	/** Where the phone comes to rest on the floor, screen up. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	FTransform PhoneRest;

	/** How far above the fallen phone the black glass "sees" from, in cm: past her shoulder, into her face. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	float GlassEyeHeight = 30.f;

	/** How far above her palms the phone sits, in cm. */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	float PhoneGripLift = 3.f;

	/** How far the droop has gone before she types: her cheek is already sliding. */
	UPROPERTY(EditAnywhere, Category = "Prologue", meta = (ClampMin = 0, ClampMax = 1))
	float StartingDroop = 0.15f;

	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 0, ClampMax = 6))
	float StartDelay = 2.f;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 0.05, ClampMax = 0.25))
	float TypeInterval = 0.11f;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 1, ClampMax = 3))
	float TypeSlowdown = 2.2f;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 0, ClampMax = 2))
	float EllipsisPause = 0.9f;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 0, ClampMax = 4))
	int32 SlipCount = 2;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 0.5, ClampMax = 2))
	float MissDelay = 1.f;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 1, ClampMax = 4))
	float SlumpDelay = 2.f;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 1.5, ClampMax = 4))
	float SlumpDuration = 2.5f;
	UPROPERTY(EditAnywhere, Category = "Prologue|Timing", meta = (ClampMin = 0.04, ClampMax = 0.2))
	float GlassBrightness = 0.08f;

	/** Off when the playable evening (AEveningDirector) hands over by calling Begin(). */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	bool bStartOnBeginPlay = true;

	/** The next chapter's map, opened once the title card has been seen (None = quit). */
	UPROPERTY(EditAnywhere, Category = "Prologue")
	FName NextLevel = TEXT("NightDesk");

	/** Seconds into the title stage before the next chapter loads. */
	UPROPERTY(EditAnywhere, Category = "Prologue", meta = (ClampMin = 3, ClampMax = 20))
	float TitleHold = 8.f;

	/** Starts the stroke: the mirror shot, the droop, the phone. */
	void Begin();

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	void ApplyDroop();
	void PlacePhoneInHands();
	void Slump();
	USkeletalMeshComponent* GetBody() const;
	ULightComponent* GetPhoneLight() const;
	/** -PrologueAutoPlay: screenshots each beat into Saved/Screenshots, then quits. */
	void AutoPlay(float DeltaSeconds);
	void Shot(const FString& Name);

	UPROPERTY()
	TObjectPtr<ULevelSequencePlayer> Player;

	UPROPERTY()
	TObjectPtr<UTextureRenderTarget2D> GlassTarget;

	TSharedPtr<SPhone> PhoneWidget;
	float TargetDroop = 0.f;
	float Droop = -1.f;
	float PhoneLightIntensity = 0.f;
	float Clock = 0.f;
	bool bPhonePlaced = false;
	bool bSlumping = false;
	float DropAt = -1.f;      // when the phone leaves her hands
	FTransform DropFrom;

	bool bAutoPlay = false;
	bool bBegun = false;
	bool bLeaving = false;
	int32 LastTyped = 0;
	EPhoneStage LastStage = EPhoneStage::Typing;
	TSet<FString> ShotsTaken;
};
