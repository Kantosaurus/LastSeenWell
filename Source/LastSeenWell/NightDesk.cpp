#include "NightDesk.h"

#include "Camera/CameraActor.h"
#include "ChapterUI.h"
#include "Kismet/GameplayStatics.h"
#include "LSWClip.h"
#include "LSWSound.h"
#include "StoryState.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "EveningCharacter.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Interactable.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UObject/ConstructorHelpers.h"
#include "UnrealClient.h"
#include "Widgets/SLeafWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogNightDesk, Log, All);

// ---------------------------------------------------------------------------------------------
using namespace LSW;

/** Booth 14's review screen: the clip, the family's reference, two stamps held for StampHold seconds. */
class SReviewScreen : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SReviewScreen) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) {}

	TFunction<void(bool)> OnStamp;  // true = CONSISTENT
	TFunction<void()> OnSkip;       // no reference: move on
	float StampHold = 3.f;

	void SetClip(const FReviewClip& InClip)
	{
		Clip = InClip;
		Selected = Clip.bInconsistentAllowed && !Clip.bConsistentAllowed ? 1 : 0;
		HoldClock = -1.f;
		FlashClock = -1.f;
		ShownClock = 0.f;
	}
	bool CanStamp(int32 Which) const { return Which == 0 ? Clip.bConsistentAllowed : Clip.bInconsistentAllowed; }
	bool HasReference() const { return Clip.bConsistentAllowed || Clip.bInconsistentAllowed; }
	void Select(int32 Which) { if (HoldClock < 0.f && FlashClock < 0.f && CanStamp(Which)) { Selected = Which; } }
	void PressHold()
	{
		if (FlashClock >= 0.f) { return; }
		if (!HasReference()) { if (ShownClock > 1.5f && OnSkip) { OnSkip(); } return; }
		if (CanStamp(Selected)) { HoldClock = 0.f; }
	}
	void ReleaseHold() { HoldClock = -1.f; }  // let go early: nothing is stamped
	bool IsHolding() const { return HoldClock >= 0.f; }
	bool IsBusy() const { return FlashClock >= 0.f; }
	float GetShownTime() const { return ShownClock; }

	void Update(float Dt)
	{
		ShownClock += Dt;
		if (FlashClock >= 0.f)
		{
			FlashClock += Dt;
			if (FlashClock > 1.1f) { FlashClock = -1.f; if (OnStamp) { OnStamp(Selected == 0); } }
			return;
		}
		if (HoldClock >= 0.f)
		{
			HoldClock += Dt;
			if (HoldClock >= StampHold) { HoldClock = -1.f; FlashClock = 0.f; }
		}
	}

	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		if (K == EKeys::Escape) { return FReply::Unhandled(); }
		if (E.IsRepeat()) { return FReply::Handled(); }
		if (K == EKeys::A || K == EKeys::Left || K == EKeys::Gamepad_DPad_Left) { Select(0); }
		else if (K == EKeys::D || K == EKeys::Right || K == EKeys::Gamepad_DPad_Right) { Select(1); }
		else if (K == EKeys::E || K == EKeys::SpaceBar || K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom) { PressHold(); }
		return FReply::Handled();
	}
	virtual FReply OnKeyUp(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		if (K == EKeys::E || K == EKeys::SpaceBar || K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom) { ReleaseHold(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonDown(const FGeometry& Geo, const FPointerEvent& M) override
	{
		const int32 Which = StampAt(Geo, M.GetScreenSpacePosition());
		if (Which >= 0) { Select(Which); }
		if (M.GetEffectingButton() == EKeys::LeftMouseButton) { PressHold(); }
		return FReply::Handled().SetUserFocus(SharedThis(this));
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent& M) override
	{
		if (M.GetEffectingButton() == EKeys::LeftMouseButton) { ReleaseHold(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseMove(const FGeometry& Geo, const FPointerEvent& M) override
	{
		const int32 Which = StampAt(Geo, M.GetScreenSpacePosition());
		if (Which >= 0) { Select(Which); }
		return FReply::Handled();
	}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer,
		const FWidgetStyle&, bool) const override
	{
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D Size(1380 * S, 430 * S);
		const FVector2D Origin = (Geo.GetLocalSize() - Size) / 2 + FVector2D(0, -40 * S);
		const FLinearColor Ink(0.80f, 0.86f, 0.82f), Dim(0.45f, 0.52f, 0.48f), Panel(0.015f, 0.02f, 0.02f, 0.94f);
		Box(Out, Layer, Geo, Origin, Size, Panel, &PanelBrush);

		const float Pad = 36 * S, Row = 46 * S;
		const FSlateFontInfo Head = Mono(16 * S), Body = Mono(19 * S);
		Text(Out, Layer + 1, Geo, Origin + FVector2D(Pad, Pad * 0.8f), FText::FromString(TEXT("REVIEW · booth 14 · reviewer 0412")), Head, Dim);
		const FText Count = FText::FromString(FString::Printf(TEXT("clip %d of 40"), Clip.Number));
		Text(Out, Layer + 1, Geo, Origin + FVector2D(Size.X - Pad - Measure(Count, Head).X, Pad * 0.8f), Count, Head, Dim);
		Box(Out, Layer + 1, Geo, Origin + FVector2D(Pad, Pad * 0.8f + 34 * S), FVector2D(Size.X - 2 * Pad, 1.5f * S), Dim, &FlatBrush);

		float Y = Pad * 0.8f + 60 * S;
		auto Field = [&](const TCHAR* Label, const FText& Value, const FLinearColor& C)
		{
			Text(Out, Layer + 1, Geo, Origin + FVector2D(Pad, Y), FText::FromString(Label), Body, Dim);
			Text(Out, Layer + 1, Geo, Origin + FVector2D(Pad + 110 * S, Y), Value, Body, C);
			Y += Row;
		};
		Field(TEXT("unit"), Clip.Unit, Ink);
		Field(TEXT("clip"), Clip.Clip, Ink);
		Field(TEXT("ref"), HasReference() ? Clip.Reference : FText::FromString(TEXT("No reference available")), HasReference() ? Ink : Dim);

		// the stamps
		const float StampW = 330 * S, StampH = 64 * S, StampY = Size.Y - Pad - StampH;
		const FText Labels[2] = {FText::FromString(TEXT("CONSISTENT")), FText::FromString(TEXT("INCONSISTENT"))};
		const FText Hint = FText::FromString(HasReference() ? TEXT("hold to stamp") : (ShownClock > 1.5f ? TEXT("press to move on") : TEXT("")));
		Text(Out, Layer + 1, Geo, Origin + FVector2D(Pad, StampY + 20 * S), Hint, Head, Dim);
		for (int32 I = 0; I < 2; ++I)
		{
			const FVector2D At = Origin + FVector2D(Size.X - Pad - (2 - I) * StampW - (1 - I) * 24 * S, StampY);
			const bool bLive = CanStamp(I);
			const bool bSel = bLive && Selected == I;
			const float A = bLive ? 1.f : 0.22f;
			Box(Out, Layer + 1, Geo, At, FVector2D(StampW, StampH), FLinearColor(Ink.R, Ink.G, Ink.B, (bSel ? 0.9f : 0.35f) * A), &OutlineBrush);
			if (bSel && HoldClock >= 0.f)
			{
				Box(Out, Layer + 2, Geo, At, FVector2D(StampW * FMath::Clamp(HoldClock / StampHold, 0.f, 1.f), StampH), FLinearColor(Ink.R, Ink.G, Ink.B, 0.28f), &FlatBrush);
			}
			const FVector2D L = Measure(Labels[I], Body);
			Text(Out, Layer + 3, Geo, At + (FVector2D(StampW, StampH) - L) / 2, Labels[I], Body,
				bSel ? FLinearColor(0.03f, 0.04f, 0.04f, 1.f) : FLinearColor(Ink.R, Ink.G, Ink.B, A * 0.75f));  // selected: dark on the lit stamp
		}
		if (FlashClock >= 0.f)
		{
			// the stamp lands across the clip
			const FText Mark = Labels[Selected];
			const FSlateFontInfo Big = Mono(64 * S);
			const FVector2D M = Measure(Mark, Big);
			const float Alpha = FMath::Clamp(FlashClock * 6.f, 0.f, 1.f);
			Text(Out, Layer + 4, Geo, Origin + (Size - M) / 2 - FVector2D(0, 30 * S), Mark, Big, FLinearColor(0.85f, 0.25f, 0.2f, 0.85f * Alpha));
		}
		return Layer + 5;
	}

private:
	int32 StampAt(const FGeometry& Geo, const FVector2D& ScreenPos) const
	{
		const FVector2D Local = Geo.AbsoluteToLocal(ScreenPos);
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D Size(1380 * S, 430 * S);
		const FVector2D Origin = (Geo.GetLocalSize() - Size) / 2 + FVector2D(0, -40 * S);
		const float Pad = 36 * S, StampW = 330 * S, StampH = 64 * S, StampY = Size.Y - Pad - StampH;
		for (int32 I = 0; I < 2; ++I)
		{
			const FVector2D At = Origin + FVector2D(Size.X - Pad - (2 - I) * StampW - (1 - I) * 24 * S, StampY);
			if (Local.X >= At.X && Local.X <= At.X + StampW && Local.Y >= At.Y && Local.Y <= At.Y + StampH) { return I; }
		}
		return -1;
	}
	void Box(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FVector2D& At, const FVector2D& Size,
		const FLinearColor& C, const FSlateBrush* Brush) const
	{
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(At))), Brush, ESlateDrawEffect::None, C);
	}

	FReviewClip Clip;
	int32 Selected = 0;
	float HoldClock = -1.f;
	float FlashClock = -1.f;
	float ShownClock = 0.f;
	FSlateRoundedBoxBrush PanelBrush{FLinearColor::White, 10.f};
	FSlateRoundedBoxBrush OutlineBrush{FLinearColor::Transparent, 6.f, FLinearColor::White, 1.5f};
	FSlateColorBrush FlatBrush{FLinearColor::White};
};

// ---------------------------------------------------------------------------------------------
ANightDeskDirector::ANightDeskDirector()
{
	PrimaryActorTick.bCanEverTick = true;
}

void ANightDeskDirector::BeginPlay()
{
	Super::BeginPlay();
	People.Gather(GetWorld(), Player);
	bAutoPlay = FParse::Param(FCommandLine::Get(), TEXT("PrologueAutoPlay"));
	for (AActor* A : HiddenUntilPantry) { if (A) { A->SetActorHiddenInGame(true); } }
	if (Booth) { Booth->OnUsed.AddUObject(this, &ANightDeskDirector::OnBoothUsed); }
	if (UStoryState* Story = UStoryState::Of(this)) { Story->SaveAt(TEXT("NightDesk"), TEXT("Chapter 9 · The Night Desk")); }

	Caption = SNew(SCaption);
	Score = LSWSound::Score(this, Music);
	Review = SNew(SReviewScreen);
	Review->StampHold = StampHold;
	Review->OnStamp = [this](bool bConsistent) { OnStamped(bConsistent); };
	Review->OnSkip = [this] { OnStamped(true); };
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Caption.ToSharedRef(), 20); }
	SetBeat(EBeat::Opening);
}

void ANightDeskDirector::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (GEngine && GEngine->GameViewport)
	{
		if (Caption) { GEngine->GameViewport->RemoveViewportWidgetContent(Caption.ToSharedRef()); }
		if (Review) { GEngine->GameViewport->RemoveViewportWidgetContent(Review.ToSharedRef()); }
	}
	Super::EndPlay(EndPlayReason);
}

void ANightDeskDirector::Shot(const FString& Name)
{
	if (!bAutoPlay || ShotsTaken.Contains(Name)) { return; }
	ShotsTaken.Add(Name);
	LSWClip::Shot(Name);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoShots"))) { return; }  // a recorded run: no screenshot hitches, no stolen clip frame
	FScreenshotRequest::RequestScreenshot(Name, true, false);
}

void ANightDeskDirector::SetBeat(EBeat B)
{
	Beat = B;
	BeatTime = 0.f;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	switch (B)
	{
	case EBeat::Opening:
		if (Player) { Player->SetPlayable(false); }
		Caption->Curtain = 1.f;
		Caption->Card = OpeningCard;
		break;
	case EBeat::Walk:
		if (Player) { Player->SetPlayable(true); }
		break;
	case EBeat::Review:
		if (Player) { Player->SetPlayable(false); Player->SetBodyHidden(true); }  // the booth camera sits where he stands
		if (PC && BoothCamera) { PC->SetViewTargetWithBlend(BoothCamera, 1.0f); }
		ClipIndex = 0;
		if (Clips.Num() > 0) { Review->SetClip(Clips[0]); }
		if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Review.ToSharedRef(), 10); }
		if (PC)
		{
			FInputModeUIOnly Mode;
			Mode.SetWidgetToFocus(Review);
			PC->SetInputMode(Mode);
			PC->SetShowMouseCursor(true);  // input.md: the cursor shows where a pointer helps
		}
		break;
	case EBeat::ToPantry:
		if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Review.ToSharedRef()); }
		if (PC) { PC->SetInputMode(FInputModeGameOnly()); PC->SetShowMouseCursor(false); }
		Caption->Card = PantryCard;
		Caption->CardAlpha = 0.f;
		if (Player) { Player->SetBodyHidden(false); }
		break;
	case EBeat::Pantry:
		LineIndex = -1;
		LineClock = 0.f;
		break;
	case EBeat::End:
		Caption->Card = EndCard;
		Caption->CardAlpha = 0.f;
		break;
	}
}

void ANightDeskDirector::OnBoothUsed(AInteractable*)
{
	if (Beat == EBeat::Walk) { SetBeat(EBeat::Review); }
}

void ANightDeskDirector::OnStamped(bool bConsistent)
{
	if (!Clips.IsValidIndex(ClipIndex)) { return; }
	LSWSound::Play2D(this, TEXT("sfx_thud"), 0.7f);  // the stamp
	const FReviewClip& C = Clips[ClipIndex];
	if (!C.Fact.IsNone() && (C.bConsistentAllowed || C.bInconsistentAllowed))
	{
		UE_LOG(LogNightDesk, Display, TEXT("fact %s = %s"), *C.Fact.ToString(), bConsistent ? TEXT("Consistent") : TEXT("Inconsistent"));
		if (UStoryState* Story = UStoryState::Of(this)) { Story->Set(C.Fact, bConsistent ? TEXT("Consistent") : TEXT("Inconsistent")); }
	}
	if (Clips.IsValidIndex(++ClipIndex)) { Review->SetClip(Clips[ClipIndex]); }
	else { SetBeat(EBeat::ToPantry); }
}

void ANightDeskDirector::Fade(float From, float To, float Seconds)
{
	Caption->Curtain = FMath::Lerp(From, To, FMath::Clamp(BeatTime / FMath::Max(Seconds, 0.01f), 0.f, 1.f));
}

void ANightDeskDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Caption) { return; }
	BeatTime += DeltaSeconds;
	LSWSound::Ride(Score, Caption->Curtain);
	const float Card = CardTime();
	auto CardAlphaAt = [this, Card](float T) { return FMath::Clamp(FMath::Min((T - CardDelay) / CardTextIn, (Card - T) / CardTextOut), 0.f, 1.f); };  // chapter-and-scene-flow.md Formula 3

	switch (Beat)
	{
	case EBeat::Opening:
		Caption->CardAlpha = CardAlphaAt(BeatTime);
		if (BeatTime > 2.f) { Shot(TEXT("n00_card")); }
		if (BeatTime > Card) { Caption->Curtain = FMath::Max(0.f, 1.f - (BeatTime - Card) / 1.5f); }
		if (BeatTime > Card + 1.5f) { SetBeat(EBeat::Walk); }
		break;

	case EBeat::Walk:
		if (bAutoPlay && Player && Booth)
		{
			const FVector To = Booth->GetActorLocation() - Player->GetActorLocation();
			if (BeatTime > 1.f) { Shot(TEXT("n01_floor")); }
			if (To.Size2D() > 60.f) { Player->SetAutopilotMove(To); }
			else
			{
				Player->SetAutopilotMove(FVector::ZeroVector);
				Player->SetActorRotation(FRotator(0, To.Rotation().Yaw, 0));
				if (Player->GetFocus() == Booth) { Player->PressUse(); }
			}
		}
		break;

	case EBeat::Review:
		Review->Update(DeltaSeconds);
		if (bAutoPlay)
		{
			if (ClipIndex == 0 && Review->GetShownTime() > 1.5f) { Shot(TEXT("n02_booth")); }
			if (ClipIndex == 3 && Review->GetShownTime() > 1.0f) { Shot(TEXT("n04_consistent_only")); }
			if (ClipIndex == 4 && Review->GetShownTime() > 2.0f) { Shot(TEXT("n05_no_reference")); }
			if (!Review->IsHolding() && !Review->IsBusy() && Review->GetShownTime() > 2.5f)
			{
				// the night as one reviewer might stamp it: the family's version where it can, else what the clip shows
				const FReviewClip& C = Clips[ClipIndex];
				Review->Select(C.bInconsistentAllowed && (ClipIndex % 2 == 0) ? 1 : 0);
				Review->PressHold();
			}
			if (ClipIndex == 0 && Review->IsHolding() && Review->GetShownTime() > 4.5f) { Shot(TEXT("n03_holding")); }
		}
		break;

	case EBeat::ToPantry:
		if (BeatTime < 1.0f) { Fade(0.f, 1.f, 1.0f); }
		else
		{
			const float T = BeatTime - 1.0f;
			Caption->Curtain = 1.f;
			Caption->CardAlpha = CardAlphaAt(T);
			if (T > 2.5f) { Shot(TEXT("n06_card_0240")); }
			if (T > 0.5f && T < 1.0f)
			{
				APlayerController* PC = GetWorld()->GetFirstPlayerController();
				if (Player && PantrySpot)
				{
					Player->SetActorLocationAndRotation(PantrySpot->GetActorLocation(), FRotator(0, PantrySpot->GetActorRotation().Yaw, 0), false, nullptr, ETeleportType::TeleportPhysics);
				}
				if (PC && PantryCamera) { PC->SetViewTarget(PantryCamera); }
			}
			if (T > Card) { Caption->Curtain = FMath::Max(0.f, 1.f - (T - Card) / 1.5f); }
			if (T > Card + 1.5f) { SetBeat(EBeat::Pantry); }
		}
		break;

	case EBeat::Pantry:
	{
		LineClock += DeltaSeconds;
		const FSpokenLine* L = PantryLines.IsValidIndex(LineIndex) ? &PantryLines[LineIndex] : nullptr;
		const float Shown = L ? FMath::Max(LineTime(L->Text.ToString().Len()), Spoken + 0.3f) : 0.f;
		if (L) { Caption->LineAlpha = FMath::Clamp(FMath::Min(LineClock * 5.f, (Shown - LineClock) * 5.f), 0.f, 1.f); }
		if (L && LineClock > 1.0f) { Shot(FString::Printf(TEXT("n07_line%d"), LineIndex)); }  // once the line is readable
		if (!L || LineClock > Shown)
		{
			// the next line, after its silence
			const int32 Next = LineIndex + 1;
			if (!PantryLines.IsValidIndex(Next))
			{
				if (LineClock > Shown + 2.0f) { SetBeat(EBeat::End); }
				break;
			}
			if (LineClock > Shown + PantryLines[Next].Pause)
			{
				LineIndex = Next;
				LineClock = 0.f;
				Caption->Speaker = PantryLines[Next].Speaker;
				Caption->Line = PantryLines[Next].Text;
				Spoken = LSWSound::Speak(this, PantryLines[Next].Speaker, PantryLines[Next].Text, Voice);
				People.Say(GetWorld(), PantryLines[Next].Speaker, PantryLines[Next].Text, Player, TEXT("JULIAN"));
				if (AActor* R = PantryLines[Next].Reveal) { R->SetActorHiddenInGame(false); }
				if (AActor* H = PantryLines[Next].Hide) { H->SetActorHiddenInGame(true); }
			}
			else
			{
				Caption->LineAlpha = 0.f;
			}
		}
		break;
	}

	case EBeat::End:
		Caption->LineAlpha = 0.f;
		if (BeatTime < 1.5f) { Fade(0.f, 1.f, 1.5f); }
		else
		{
			Caption->Curtain = 1.f;
			Caption->CardAlpha = CardAlphaAt(BeatTime - 1.5f);
			if (BeatTime > 4.5f) { Shot(TEXT("n08_card_0814")); }
			if (BeatTime > 1.5f + Card + 0.5f && !bLeaving)
			{
				bLeaving = true;  // running order: ch09 After = Next, Vance's 08:14
				LSWOpenLevel(this, NextLevel);
			}
		}
		break;
	}
}
