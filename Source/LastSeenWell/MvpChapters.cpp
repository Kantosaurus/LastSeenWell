#include "MvpChapters.h"

#include "Camera/CameraActor.h"
#include "ChapterUI.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "EveningCharacter.h"
#include "GameFramework/PlayerController.h"
#include "Interactable.h"
#include "Kismet/GameplayStatics.h"
#include "LSWClip.h"
#include "LSWSound.h"
#include "StoryState.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogChapter, Log, All);
using namespace LSW;

// =============================================================================================
/** Vance's batch at 08:14: forty rows, row 19 among them; Approve all and Defer are holds. */
class SBatchScreen : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SBatchScreen) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) {}

	struct FRow { int32 Index; FString Unit; int32 Fidelity; FString Note; bool bReviewer = false; };
	TArray<FRow> Rows;
	float HoldTime = 3.f;
	FString Justification;

	// --- state ---
	int32 Sel = 0;            // 0..Rows.Num()-1 rows, Rows.Num() = Approve all
	int32 Open = -1;          // the row being read
	int32 DetailSel = 1;      // 0 Defer, 1 Close
	enum class EHold : uint8 { None, Approve, Defer } Hold = EHold::None;
	float HoldClock = 0.f;
	bool bTyping = false;
	int32 Typed = 0;
	bool bDeferred = false;
	float Clock = 14 * 60.f;  // seconds past 08:00 → 08:14:00
	float FlashClock = -1.f;
	bool bDone = false;

	int32 Row19() const { return Rows.IndexOfByPredicate([](const FRow& R) { return R.Index == 19; }); }
	bool CanDefer() const { return Open >= 0 && Rows[Open].Index == 19 && !bDeferred; }
	int32 ApproveCount() const { return Rows.Num() - (bDeferred ? 1 : 0); }

	void Move(int32 D) { if (Open < 0 && Hold == EHold::None) { Sel = FMath::Clamp(Sel + D, 0, Rows.Num()); } }
	void OpenSelected() { if (Sel < Rows.Num()) { Open = Sel; DetailSel = CanDefer() ? 0 : 1; } }
	void Close() { Open = -1; Hold = EHold::None; }
	void Press()
	{
		if (bTyping || FlashClock >= 0.f) { return; }
		if (Open >= 0)
		{
			if (DetailSel == 0 && CanDefer()) { Hold = EHold::Defer; HoldClock = 0.f; }
			else { Close(); }
			return;
		}
		if (Sel == Rows.Num()) { Hold = EHold::Approve; HoldClock = 0.f; }
		else { OpenSelected(); }
	}
	void Release() { Hold = EHold::None; }  // let go early: nothing happens
	void TypeOne()
	{
		if (!bTyping) { return; }
		if (++Typed >= Justification.Len()) { bTyping = false; bDeferred = true; Close(); }  // input.md Rule 7: authored text, one key one letter
	}

	void Update(float Dt)
	{
		if (Open < 0 && !bTyping && FlashClock < 0.f) { Clock += Dt; }  // opening a row holds the clock
		if (FlashClock >= 0.f) { FlashClock += Dt; if (FlashClock > 1.4f) { bDone = true; } return; }
		if (Hold == EHold::None) { return; }
		HoldClock += Dt;
		if (HoldClock < HoldTime) { return; }
		if (Hold == EHold::Approve) { FlashClock = 0.f; }
		else { bTyping = true; Typed = 0; }
		Hold = EHold::None;
	}

	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		if (K == EKeys::Escape) { return FReply::Unhandled(); }
		if (E.IsRepeat()) { return FReply::Handled(); }
		if (bTyping) { if (K != EKeys::BackSpace) { TypeOne(); } return FReply::Handled(); }
		if (K == EKeys::W || K == EKeys::Up || K == EKeys::Gamepad_DPad_Up) { Move(-1); }
		else if (K == EKeys::S || K == EKeys::Down || K == EKeys::Gamepad_DPad_Down) { Move(1); }
		else if (Open >= 0 && (K == EKeys::A || K == EKeys::Left || K == EKeys::D || K == EKeys::Right)) { DetailSel = CanDefer() ? 1 - DetailSel : 1; }
		else if (K == EKeys::E || K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) { Press(); }
		else if (K == EKeys::Q || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right) { if (Open >= 0) { Close(); } }
		return FReply::Handled();
	}
	virtual FReply OnKeyUp(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		if (K == EKeys::E || K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) { Release(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseWheel(const FGeometry&, const FPointerEvent& M) override { Move(M.GetWheelDelta() > 0 ? -1 : 1); return FReply::Handled(); }
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent& M) override
	{
		if (bTyping) { TypeOne(); }
		else if (M.GetEffectingButton() == EKeys::RightMouseButton) { Close(); }
		else { Press(); }
		return FReply::Handled().SetUserFocus(SharedThis(this));
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { Release(); return FReply::Handled(); }

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer,
		const FWidgetStyle&, bool) const override
	{
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D Size(1400 * S, 860 * S), O = (Geo.GetLocalSize() - Size) / 2;
		const FLinearColor Ink(0.86f, 0.88f, 0.9f), Dim(0.5f, 0.55f, 0.6f), Panel(0.03f, 0.035f, 0.045f, 0.96f), Mark(0.95f, 0.75f, 0.55f);
		Box(Out, Layer, Geo, O, Size, &PanelBrush, Panel);
		const float Pad = 36 * S;
		const FSlateFontInfo Head = Mono(17 * S), Body = Mono(18 * S);

		const int32 Secs = int32(Clock);
		const FText ClockText = FText::FromString(FString::Printf(TEXT("08:%02d:%02d%s"), Secs / 60, Secs % 60, Open >= 0 || bTyping ? TEXT("  · held") : TEXT("")));
		Text(Out, Layer + 1, Geo, O + FVector2D(Pad, Pad), FText::FromString(TEXT("BATCH · Wednesday · Fidelity review · Dr E. Vance")), Head, Dim);
		Text(Out, Layer + 1, Geo, O + FVector2D(Size.X - Pad - Measure(ClockText, Head).X, Pad), ClockText, Head, Open >= 0 ? Mark : Dim);
		Box(Out, Layer + 1, Geo, O + FVector2D(Pad, Pad + 32 * S), FVector2D(Size.X - 2 * Pad, 1.5f * S), &Flat, Dim);

		// the rows (a window of them around the selection)
		const int32 Visible = 15;
		const int32 First = FMath::Clamp(Sel - Visible / 2, 0, FMath::Max(0, Rows.Num() - Visible));
		const float RowH = 38 * S;
		for (int32 I = First; I < FMath::Min(First + Visible, Rows.Num()); ++I)
		{
			const FRow& R = Rows[I];
			const FVector2D At = O + FVector2D(Pad, Pad + 50 * S + (I - First) * RowH);
			if (I == Sel && Open < 0) { Box(Out, Layer + 1, Geo, At - FVector2D(8, 4) * S, FVector2D(Size.X - 2 * Pad + 16 * S, RowH - 2 * S), &RowBrush, FLinearColor(1, 1, 1, 0.08f)); }
			const bool bHeldBack = bDeferred && R.Index == 19;
			const FLinearColor C = bHeldBack ? Dim : Ink;
			Text(Out, Layer + 2, Geo, At, FText::FromString(FString::Printf(TEXT("%02d"), R.Index)), Body, Dim);
			Text(Out, Layer + 2, Geo, At + FVector2D(60 * S, 0), FText::FromString(R.Unit), Body, C);
			Text(Out, Layer + 2, Geo, At + FVector2D(470 * S, 0), FText::FromString(FString::Printf(TEXT("Fidelity %d"), R.Fidelity)), Body, C);
			Text(Out, Layer + 2, Geo, At + FVector2D(650 * S, 0), FText::FromString(bHeldBack ? TEXT("deferred") : *R.Note), Body, bHeldBack ? Mark : C);
			if (R.bReviewer) { Text(Out, Layer + 2, Geo, At + FVector2D(1060 * S, 0), FText::FromString(TEXT("reviewer 0412")), Body, Dim); }
		}

		// Approve all (N): the hold
		const FText Approve = FText::FromString(FString::Printf(TEXT("Approve all (%d)"), ApproveCount()));
		const FVector2D BSize(360 * S, 62 * S), BAt = O + FVector2D(Size.X - Pad - BSize.X, Size.Y - Pad - BSize.Y);
		const bool bOnApprove = Sel == Rows.Num() && Open < 0;
		Frame(Out, Layer + 1, Geo, BAt, BSize, FLinearColor(Ink.R, Ink.G, Ink.B, bOnApprove ? 1.f : 0.4f), 1.5f * S);
		if (Hold == EHold::Approve) { Box(Out, Layer + 2, Geo, BAt, FVector2D(BSize.X * FMath::Clamp(HoldClock / HoldTime, 0.f, 1.f), BSize.Y), &RowBrush, FLinearColor(Mark.R, Mark.G, Mark.B, 0.35f)); }
		Text(Out, Layer + 3, Geo, BAt + (BSize - Measure(Approve, Body)) / 2, Approve, Body, FLinearColor(Ink.R, Ink.G, Ink.B, bOnApprove ? 1.f : 0.6f));
		Text(Out, Layer + 1, Geo, O + FVector2D(Pad, Size.Y - Pad - 44 * S), FText::FromString(TEXT("W/S choose · E open a row · hold E on Approve all")), Head, Dim);

		// an open row
		if (Open >= 0)
		{
			const FRow& R = Rows[Open];
			const FVector2D DSize(900 * S, 330 * S), DAt = (Geo.GetLocalSize() - DSize) / 2;
			Box(Out, Layer + 4, Geo, DAt, DSize, &PanelBrush, FLinearColor(0.05f, 0.055f, 0.07f, 0.99f));
			Frame(Out, Layer + 4, Geo, DAt, DSize, FLinearColor(Dim.R, Dim.G, Dim.B, 0.8f), 1.5f * S);
			const float P = 30 * S;
			Text(Out, Layer + 5, Geo, DAt + FVector2D(P, P), FText::FromString(FString::Printf(TEXT("row %02d · %s"), R.Index, *R.Unit)), Body, Ink);
			Text(Out, Layer + 5, Geo, DAt + FVector2D(P, P + 40 * S), FText::FromString(FString::Printf(TEXT("Fidelity %d · %s"), R.Fidelity, *R.Note)), Body, Ink);
			Text(Out, Layer + 5, Geo, DAt + FVector2D(P, P + 80 * S), FText::FromString(R.bReviewer ? TEXT("flagged by reviewer 0412, last night") : TEXT("flagged automatically")), Body, Dim);
			if (bTyping || (bDeferred && R.Index == 19))
			{
				const FString Shown = bTyping ? Justification.Left(Typed) + TEXT("_") : Justification;
				Text(Out, Layer + 5, Geo, DAt + FVector2D(P, P + 140 * S), FText::FromString(TEXT("Justification")), Head, Dim);
				Text(Out, Layer + 5, Geo, DAt + FVector2D(P, P + 170 * S), FText::FromString(Shown), Body, Mark);
			}
			const FText Labels[2] = {FText::FromString(TEXT("Defer")), FText::FromString(TEXT("Close"))};
			for (int32 I = 0; I < 2; ++I)
			{
				if (I == 0 && !CanDefer()) { continue; }
				const FVector2D BS(200 * S, 54 * S), At = DAt + FVector2D(DSize.X - P - (2 - I) * BS.X - (1 - I) * 20 * S, DSize.Y - P - BS.Y);
				Frame(Out, Layer + 5, Geo, At, BS, FLinearColor(Ink.R, Ink.G, Ink.B, DetailSel == I ? 1.f : 0.4f), 1.5f * S);
				if (I == 0 && Hold == EHold::Defer) { Box(Out, Layer + 6, Geo, At, FVector2D(BS.X * FMath::Clamp(HoldClock / HoldTime, 0.f, 1.f), BS.Y), &RowBrush, FLinearColor(Mark.R, Mark.G, Mark.B, 0.35f)); }
				Text(Out, Layer + 7, Geo, At + (BS - Measure(Labels[I], Body)) / 2, Labels[I], Body, Ink);
			}
		}
		if (FlashClock >= 0.f)
		{
			const FText Done = FText::FromString(TEXT("APPROVED"));
			const FSlateFontInfo Big = Mono(60 * S);
			Text(Out, Layer + 8, Geo, (Geo.GetLocalSize() - Measure(Done, Big)) / 2, Done, Big, FLinearColor(Mark.R, Mark.G, Mark.B, FMath::Clamp(FlashClock * 5.f, 0.f, 1.f)));
		}
		return Layer + 9;
	}

private:
	FSlateRoundedBoxBrush PanelBrush{FLinearColor::White, 10.f};
	FSlateRoundedBoxBrush RowBrush{FLinearColor::White, 4.f};
	FSlateColorBrush Flat{FLinearColor::White};
};

// =============================================================================================
AChapterDirector::AChapterDirector()
{
	PrimaryActorTick.bCanEverTick = true;
}

void AChapterDirector::BeginPlay()
{
	Super::BeginPlay();
	bAutoPlay = FParse::Param(FCommandLine::Get(), TEXT("PrologueAutoPlay"));
	if (Focus) { Focus->OnUsed.AddUObject(this, &AChapterDirector::OnFocusUsed); }
	if (UStoryState* Story = UStoryState::Of(this)) { Story->SaveAt(UGameplayStatics::GetCurrentLevelName(this), ChapterTitle.ToString()); }
	Caption = SNew(SCaption);
	Tracker = SNew(STracker);
	Score = LSWSound::Score(this, Music);
	LSWSound::RecordStart(this);
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Caption.ToSharedRef(), 20); }
	SetBeat(EBeat::Opening);
}

void AChapterDirector::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (GEngine && GEngine->GameViewport)
	{
		if (Caption) { GEngine->GameViewport->RemoveViewportWidgetContent(Caption.ToSharedRef()); }
		if (Tracker) { GEngine->GameViewport->RemoveViewportWidgetContent(Tracker.ToSharedRef()); }
	}
	LSWSound::RecordStop(this);
	Super::EndPlay(EndPlayReason);
}

float AChapterDirector::CardAlphaAt(float T) const
{
	return FMath::Clamp(FMath::Min((T - CardDelay) / CardTextIn, (CardTime() - T) / CardTextOut), 0.f, 1.f);  // chapter-and-scene-flow.md Formula 3
}

void AChapterDirector::Shot(const FString& Name)
{
	if (!bAutoPlay || ShotsTaken.Contains(Name)) { return; }
	ShotsTaken.Add(Name);
	LSWClip::Shot(Name);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoShots"))) { return; }  // a recorded run: no screenshot hitches, no stolen clip frame
	FScreenshotRequest::RequestScreenshot(Name, true, false);
}

void AChapterDirector::ShowLine(const FText& Speaker, const FText& Line)
{
	Caption->Speaker = Speaker;
	Caption->Line = Line;
	LineTime = 0.f;
	LineShown = FMath::Clamp(1.2f + 0.05f * Line.ToString().Len(), 1.5f, 8.0f) + 1.5f;  // dialogue-and-choices.md line_time, read slowly
}

void AChapterDirector::OnFocusUsed(AInteractable*)
{
	if (Beat == EBeat::Walk) { SetBeat(EBeat::Scene); }
}

void AChapterDirector::SetBeat(EBeat B)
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
	case EBeat::Scene:
		BeginScene();
		break;
	case EBeat::Closing:
		if (Player) { Player->SetPlayable(false); }
		break;
	case EBeat::Tracker:
		Tracker->Mug = STracker::EMug(TrackerMug());
		Tracker->Button = TrackerButton;
		Tracker->Alpha = 0.f;
		Tracker->OnContinue = [this]
		{
			if (Beat != EBeat::Tracker) { return; }
			if (NextLevel.IsNone()) { SetBeat(EBeat::Title); }
			else if (!bLeaving) { bLeaving = true; LSWOpenLevel(this, NextLevel); }
		};
		if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Tracker.ToSharedRef(), 25); }  // over the curtain: it fades in from black
		if (PC)
		{
			FInputModeUIOnly Mode;
			Mode.SetWidgetToFocus(Tracker);
			PC->SetInputMode(Mode);
			PC->SetShowMouseCursor(true);
		}
		break;
	case EBeat::Title:
		if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Tracker.ToSharedRef()); }
		Caption->Curtain = 1.f;
		Caption->Card = TitleCard;
		Caption->CardAlpha = 0.f;
		break;
	}
}

void AChapterDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Caption) { return; }
	BeatTime += DeltaSeconds;
	const float Card = CardTime();
	LSWSound::Ride(Score, Caption->Curtain);
	if (LineTime >= 0.f)
	{
		LineTime += DeltaSeconds;
		Caption->LineAlpha = FMath::Clamp(FMath::Min(LineTime * 4.f, (LineShown - LineTime) * 4.f), 0.f, 1.f);
		if (LineTime > LineShown) { LineTime = -1.f; Caption->LineAlpha = 0.f; }
	}

	switch (Beat)
	{
	case EBeat::Opening:
		Caption->CardAlpha = CardAlphaAt(BeatTime);
		if (BeatTime > 2.5f) { Shot(GetName().Left(3) + TEXT("_00_card")); }
		if (BeatTime > Card) { Caption->Curtain = FMath::Max(0.f, 1.f - (BeatTime - Card) / 1.5f); }
		if (BeatTime > Card + 1.5f) { SetBeat(EBeat::Walk); }
		break;

	case EBeat::Walk:
		if (bAutoPlay && Player && Focus)
		{
			const FVector To = Focus->GetActorLocation() - Player->GetActorLocation();
			if (BeatTime > 1.f) { Shot(GetName().Left(3) + TEXT("_01_walk")); }
			if (To.Size2D() > 75.f) { Player->SetAutopilotMove(To); }
			else
			{
				Player->SetAutopilotMove(FVector::ZeroVector);
				Player->SetActorRotation(FRotator(0, To.Rotation().Yaw, 0));
				if (AController* C = Player->GetController()) { C->SetControlRotation(FRotator(-12, To.Rotation().Yaw, 0)); }
				if (Player->GetFocus() == Focus && BeatTime > 2.f)
				{
					Shot(GetName().Left(3) + TEXT("_02_focus"));
					Player->PressUse();
				}
			}
		}
		break;

	case EBeat::Scene:
		TickScene(DeltaSeconds);
		break;

	case EBeat::Closing:
		Caption->Curtain = FMath::Clamp(BeatTime / 1.0f, 0.f, 1.f);
		if (BeatTime > 1.2f)
		{
			if (!TrackerButton.IsEmpty()) { SetBeat(EBeat::Tracker); }
			else if (!NextLevel.IsNone() && !bLeaving) { bLeaving = true; LSWOpenLevel(this, NextLevel); }
			else { SetBeat(EBeat::Title); }
		}
		break;

	case EBeat::Tracker:
		Tracker->Alpha = FMath::Clamp(BeatTime / 1.0f, 0.f, 1.f);
		if (BeatTime - DeltaSeconds <= 0.f) { TrackerScore = LSWSound::Score(this, TEXT("mus_title")); }
		LSWSound::Ride(TrackerScore, 1.f - FMath::Clamp(BeatTime / 3.f, 0.f, 1.f));
		if (bAutoPlay && BeatTime > 3.f) { Shot(GetName().Left(3) + TEXT("_09_tracker")); }
		if (bAutoPlay && BeatTime > 4.f) { Tracker->Continue(); }
		break;

	case EBeat::Title:
		Caption->CardAlpha = CardAlphaAt(BeatTime);
		if (BeatTime > 3.f) { Shot(TEXT("zz_title")); }
		if (BeatTime > Card + 1.f) { FPlatformMisc::RequestExit(false); }  // the MVP ends here
		break;
	}
}

// =============================================================================================
void AFloor0814Director::BeginScene()
{
	if (Player) { Player->SetPlayable(false); Player->SetBodyHidden(true); }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (PC && ConsoleCamera) { PC->SetViewTargetWithBlend(ConsoleCamera, 1.0f); }

	// the batch: forty rows; the night's INCONSISTENT stamps are rows Vance can recognise (synergy-mechanic.md Rule 13)
	Batch = SNew(SBatchScreen);
	Batch->HoldTime = HoldTime;
	Batch->Justification = Justification;
	const UStoryState* Story = UStoryState::Of(this);
	auto Stamped = [Story](const TCHAR* Key) { return Story && Story->Get(Key) == FName(TEXT("Inconsistent")); };
	static const TCHAR* Relations[] = {TEXT("father"), TEXT("mother"), TEXT("wife"), TEXT("husband"), TEXT("son"), TEXT("daughter"), TEXT("brother"), TEXT("grandmother")};
	static const TCHAR* Places[] = {TEXT("Jacinto"), TEXT("Bedok"), TEXT("Toa Payoh"), TEXT("Jurong"), TEXT("Serangoon"), TEXT("Clementi")};
	static const TCHAR* Notes[] = {TEXT("drift: routine"), TEXT("drift: vocabulary"), TEXT("drift: habit"), TEXT("drift: preference"), TEXT("drift: memory order")};
	for (int32 I = 1; I <= 40; ++I)
	{
		SBatchScreen::FRow R{I, FString::Printf(TEXT("%s · %s"), Relations[(I * 5) % 8], Places[(I * 7) % 6]), 52 + (I * 13) % 41, Notes[(I * 3) % 5]};
		if (I == 3 && Stamped(TEXT("state.NightDesk.Stamp.Laugh"))) { R = {I, TEXT("wife · Jacinto"), 71, TEXT("drift: laughter"), true}; }
		if (I == 6 && Stamped(TEXT("state.NightDesk.Stamp.RowSix"))) { R = {I, TEXT("father · Bedok"), 66, TEXT("drift: asks after daughter"), true}; }
		if (I == 12 && Stamped(TEXT("state.NightDesk.Stamp.Unit27"))) { R = {I, TEXT("husband · unit 27"), 64, TEXT("drift: route home"), true}; }
		if (I == 19) { R = {I, TEXT("mother · Jacinto"), 49, TEXT("targeted purge")}; }  // Maya's row is in every batch (Canon)
		Batch->Rows.Add(R);
	}
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Batch.ToSharedRef(), 10); }
	if (PC)
	{
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(Batch);
		PC->SetInputMode(Mode);
		PC->SetShowMouseCursor(true);
	}
	AutoStep = 0;
	AutoClock = 0.f;
}

void AFloor0814Director::TickScene(float DeltaSeconds)
{
	if (!Batch) { return; }
	Batch->Update(DeltaSeconds);
	if (Batch->bDone)
	{
		LSWSound::Play2D(this, TEXT("sfx_thud"), 0.7f);  // Approve all
		const FName Row19 = Batch->bDeferred ? TEXT("Deferred") : TEXT("Purged");
		if (UStoryState* Story = UStoryState::Of(this)) { Story->Set(TEXT("state.Row19"), Row19); }
		UE_LOG(LogChapter, Display, TEXT("08:14 done: row 19 %s"), *Row19.ToString());
		if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Batch.ToSharedRef()); }
		Batch.Reset();
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->SetInputMode(FInputModeGameOnly()); PC->SetShowMouseCursor(false); }
		EndScene();
		return;
	}
	if (!bAutoPlay) { return; }

	// self-play: read the reviewer's rows, open Maya's, then (with -Defer19) defer it; approve all
	AutoClock += DeltaSeconds;
	const bool bDefer = FParse::Param(FCommandLine::Get(), TEXT("Defer19"));
	const int32 R19 = Batch->Row19();
	auto After = [this](float T) { if (AutoClock < T) { return false; } AutoClock = 0.f; ++AutoStep; return true; };
	switch (AutoStep)
	{
	// (a shot is taken at the end of its frame, so nothing closes in the step that shoots)
	case 0: if (After(1.5f)) { Shot(TEXT("flo_03_batch")); Batch->Sel = 2; } break;
	case 1: if (After(0.8f)) { Batch->OpenSelected(); } break;
	case 2: if (After(1.2f)) { Shot(TEXT("flo_04_row03")); } break;
	case 3: if (After(0.3f)) { Batch->Close(); Batch->Sel = R19; } break;
	case 4: if (After(1.0f)) { Batch->OpenSelected(); } break;
	case 5: if (After(1.2f)) { Shot(TEXT("flo_05_row19")); } break;
	case 6: if (After(0.3f)) { if (bDefer) { Batch->Press(); } else { Batch->Close(); AutoStep = 9; } } break;
	case 7: if (Batch->bTyping) { AutoStep = 8; AutoClock = 0.f; } break;
	case 8: if (AutoClock > 0.06f) { AutoClock = 0.f; Batch->TypeOne(); if (Batch->Typed == 20) { Shot(TEXT("flo_06_typing")); } if (!Batch->bTyping) { AutoStep = 9; } } break;
	case 9: if (After(1.0f)) { Batch->Sel = Batch->Rows.Num(); } break;
	case 10: if (After(0.8f)) { Batch->Press(); } break;
	case 11: if (AutoClock > 1.5f) { Shot(TEXT("flo_07_approving")); } break;
	default: break;
	}
}

void AFloor0814Director::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Batch && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Batch.ToSharedRef()); }
	Super::EndPlay(EndPlayReason);
}

// =============================================================================================
void AKitchenDirector::BeginPlay()
{
	// SecondMug: Purged → One; Deferred, or nothing recorded (dev start) → Two (synergy-mechanic.md Edge Cases)
	const UStoryState* Story = UStoryState::Of(this);
	const FName Row19 = Story ? Story->Get(TEXT("state.Row19")) : NAME_None;
	if (Row19.IsNone()) { UE_LOG(LogChapter, Warning, TEXT("07:40: state.Row19 never set; the second mug latches Two")); }
	bOne = Row19 == FName(TEXT("Purged"));
	if (SecondMug) { SecondMug->SetActorHiddenInGame(bOne); SecondMug->bEnabled = !bOne; }
	if (EmptyPlace) { EmptyPlace->bEnabled = bOne; }
	Focus = bOne ? EmptyPlace : SecondMug;
	UE_LOG(LogChapter, Display, TEXT("07:40: %s"), bOne ? TEXT("one mug") : TEXT("two mugs"));
	Super::BeginPlay();
}

void AKitchenDirector::BeginScene()
{
	if (Player) { Player->SetPlayable(false); }
	ShowLine(FText::GetEmpty(), bOne ? LineOne : LineTwo);  // the look-closer line
}

void AKitchenDirector::TickScene(float)
{
	if (BeatTime > 2.0f) { Shot(TEXT("kit_03_line")); }
	if (LineTime < 0.f && BeatTime > 2.5f) { EndScene(); }
}
