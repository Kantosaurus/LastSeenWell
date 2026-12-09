#include "StoryChapter.h"

#include "AudioDevice.h"
#include "Camera/CameraActor.h"
#include "ChapterUI.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "EveningCharacter.h"
#include "GameFramework/SpringArmComponent.h"
#include "Interactable.h"
#include "DynamicRHI.h"
#include "HAL/PlatformMemory.h"
#include "Kismet/GameplayStatics.h"
#include "LSWSound.h"
#include "NavigationPath.h"
#include "NavigationSystem.h"
#include "RenderTimer.h"
#include "StoryState.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogStoryChapter, Log, All);
using namespace LSW;

namespace
{
	const FLinearColor Ink = Paper, Aegis(0.72f, 0.9f, 0.88f);
	bool IsConfirm(const FKey& K) { return K == EKeys::E || K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom; }
	bool IsUp(const FKey& K) { return K == EKeys::W || K == EKeys::Up || K == EKeys::Gamepad_DPad_Up; }
	bool IsDown(const FKey& K) { return K == EKeys::S || K == EKeys::Down || K == EKeys::Gamepad_DPad_Down; }

	/**
	 * A left-aligned column of options (dialogue-and-choices.md: Options): unfocused dim, the focused one full with a short
	 * rule before it; a hold fills that rule. Focus is brightness, never a box. Used by the choice, pause and title screens.
	 */
	float ListRow(const FSlateFontInfo& Font) { return Font.Size * (Font.LetterSpacing > 0 ? 2.9f : 2.15f); }

	void DrawList(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FVector2D& Left, const TArray<FText>& Items,
		int32 Sel, float S, const FSlateFontInfo& Font, const FLinearColor& C, float Progress = -1.f, float Alpha = 1.f, bool bOverScene = false)
	{
		const float RowH = ListRow(Font);
		for (int32 I = 0; I < Items.Num(); ++I)
		{
			const FVector2D M = Measure(Items[I], Font);
			const FVector2D At(Left.X, Left.Y + I * RowH);
			const FLinearColor Lamp(C.R, C.G, C.B, (I == Sel ? 1.f : 0.62f) * Alpha);
			if (I == Sel)
			{
				const float W = 14 * S;
				const FVector2D R(At.X - W - 14 * S, At.Y + M.Y * 0.52f);
				Rule(Out, Layer, Geo, R, W, 1.f * S, FLinearColor(C.R, C.G, C.B, (Progress >= 0.f ? 0.3f : 0.9f) * Alpha));
				if (Progress > 0.f) { Rule(Out, Layer + 1, Geo, R, W * Progress, 1.5f * S, Lamp); }
			}
			if (bOverScene) { Lit(Out, Layer + 1, Geo, At, Items[I], Font, Lamp); }
			else { Text(Out, Layer + 2, Geo, At, Items[I], Font, Lamp); }
		}
	}

	/** Menus: small spaced capitals. */
	TArray<FText> CapsAll(const TArray<FText>& Items) { TArray<FText> R; for (const FText& T : Items) { R.Add(Caps(T)); } return R; }
}

// =============================================================================================
/** A choice: the prompt, the options, an optional timer (a thin line, never a number), held options. */
class SChoiceScreen : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SChoiceScreen) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) {}

	TFunction<void(int32)> OnChoose;  // index into Labels
	FText Prompt;
	TArray<FText> Labels;
	TArray<bool> Holds;
	bool bAegis = false;
	float Timer = 0.f, Left = 0.f;
	int32 Silence = -1;
	int32 Sel = 0;
	float HoldClock = -1.f;
	float Shown = 0.f;
	bool bDone = false;

	void Open(const FText& InPrompt, const TArray<FText>& InLabels, const TArray<bool>& InHolds, bool bInAegis, float InTimer, int32 InSilence)
	{
		Prompt = InPrompt; Labels = InLabels; Holds = InHolds; bAegis = bInAegis; Timer = Left = InTimer; Silence = InSilence;
		Sel = 0; HoldClock = -1.f; Shown = 0.f; bDone = false;
	}
	void Choose(int32 I) { if (!bDone && Labels.IsValidIndex(I)) { bDone = true; if (OnChoose) { OnChoose(I); } } }
	void Press() { if (Shown < 0.4f || bDone) { return; } if (Holds.IsValidIndex(Sel) && Holds[Sel]) { HoldClock = 0.f; } else { Choose(Sel); } }
	void Release() { HoldClock = -1.f; }
	void Update(float Dt)
	{
		Shown += Dt;
		if (bDone) { return; }
		if (HoldClock >= 0.f && (HoldClock += Dt) >= 3.f) { Choose(Sel); return; }  // hold_confirm_time
		if (Timer > 0.f && HoldClock < 0.f && (Left -= Dt) <= 0.f) { Choose(Silence >= 0 ? Silence : 0); }
	}

	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		if (K == EKeys::Escape) { return FReply::Unhandled(); }
		if (E.IsRepeat()) { return FReply::Handled(); }
		if (IsUp(K) && HoldClock < 0.f) { Sel = (Sel + Labels.Num() - 1) % FMath::Max(1, Labels.Num()); }
		else if (IsDown(K) && HoldClock < 0.f) { Sel = (Sel + 1) % FMath::Max(1, Labels.Num()); }
		else if (IsConfirm(K)) { Press(); }
		return FReply::Handled();
	}
	virtual FReply OnKeyUp(const FGeometry&, const FKeyEvent& E) override { if (IsConfirm(E.GetKey())) { Release(); } return FReply::Handled(); }
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { Press(); return FReply::Handled(); }
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { Release(); return FReply::Handled(); }
	virtual FReply OnMouseWheel(const FGeometry&, const FPointerEvent& M) override
	{
		if (HoldClock < 0.f && Labels.Num() > 0) { Sel = (Sel + (M.GetWheelDelta() > 0 ? Labels.Num() - 1 : 1)) % Labels.Num(); }
		return FReply::Handled();
	}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D G = Geo.GetLocalSize();
		const float A = FMath::Clamp(Shown * 4.f, 0.f, 1.f);
		const FLinearColor C = bAegis ? Aegis : Ink;
		// lower left, like a menu, clear of the subtitles; the machine speaks in mono under its name, people in the sans
		const FSlateFontInfo PF = bAegis ? Mono(16 * S) : Type(18 * S, TEXT("Oblique")), OF = bAegis ? Mono(19 * S) : Type(24 * S);
		const float L = G.X * 0.075f;
		const TArray<FText> Rows = Prompt.IsEmpty() ? TArray<FText>() : Wrap(Prompt, PF, G.X * 0.36f);
		const float RowH = PF.Size * 1.5f * (96.f / 72.f), PromptH = Rows.Num() * RowH, ListH = Labels.Num() * ListRow(OF);
		const float ListTop = G.Y - 110 * S - ListH, PromptTop = ListTop - PromptH - (Rows.Num() > 0 ? 18 * S : 0.f);
		LSW::Shade(Out, Layer, Geo, PromptTop - (bAegis ? 170 : 130) * S, (bAegis ? 1.5f : 1.3f) * A);  // its own: the caption's lies above this layer
		if (bAegis)
		{
			const FSlateFontInfo HF = Mono(12 * S, TEXT("Regular"), 300);
			const float HY = PromptTop - 40 * S;
			Lit(Out, Layer, Geo, FVector2D(L, HY), FText::FromString(TEXT("AEGIS  \u00B7  SELF-MAINTENANCE")), HF, FLinearColor(C.R, C.G, C.B, 0.7f * A));
			Rule(Out, Layer, Geo, FVector2D(L, HY + 26 * S), 40 * S, 1.f * S, FLinearColor(C.R, C.G, C.B, 0.7f * A));
		}
		for (int32 I = 0; I < Rows.Num(); ++I)
		{
			Lit(Out, Layer + 1, Geo, FVector2D(L, PromptTop + I * RowH), Rows[I], PF, FLinearColor(C.R, C.G, C.B, (bAegis ? 0.85f : 0.72f) * A));
		}
		DrawList(Out, Layer + 2, Geo, FVector2D(L, ListTop), Labels, Sel, S, OF, C, HoldClock >= 0.f ? FMath::Clamp(HoldClock / 3.f, 0.f, 1.f) : -1.f, A, true);
		if (Timer > 0.f)
		{
			const float W = 160 * S * FMath::Clamp(Left / Timer, 0.f, 1.f);  // the time left, one thin rule shortening to the left
			Box(Out, Layer + 2, Geo, FVector2D(L, ListTop + ListH + 8 * S), FVector2D(W, 1.f * S), &Flat, FLinearColor(C.R, C.G, C.B, 0.5f * A));
		}
		return Layer + 5;
	}

private:
	FSlateColorBrush Flat{FLinearColor::White};
};

// =============================================================================================
/** A phone screen: messages arrive one by one; the last may be typed, one key one letter (input.md Rule 7). */
class SPhoneScreen : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SPhoneScreen) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) {}

	TFunction<void()> OnDone;
	TFunction<void(bool)> OnTick;  // true: a typed letter; false: a message arriving
	FText Contact;
	TArray<FText> From, Body;
	bool bTyped = false;
	int32 ShownCount = 0, Typed = 0;
	float Clock = 0.f;
	bool bDone = false;

	void Open(const FText& InContact, const TArray<FText>& InFrom, const TArray<FText>& InBody, bool bInTyped)
	{
		Contact = InContact; From = InFrom; Body = InBody; bTyped = bInTyped; ShownCount = 0; Typed = 0; Clock = 0.f; bDone = false;
	}
	bool Typing() const { return bTyped && ShownCount == Body.Num() && Typed < Body.Last().ToString().Len(); }
	bool Complete() const { return ShownCount == Body.Num() && !Typing(); }
	void Key()
	{
		if (Typing()) { ++Typed; if (OnTick) { OnTick(true); } return; }
		if (Complete() && Clock > 0.8f && !bDone) { bDone = true; if (OnDone) { OnDone(); } }
	}
	void Update(float Dt)
	{
		Clock += Dt;
		const int32 Incoming = bTyped ? Body.Num() - 1 : Body.Num();
		if (ShownCount < Incoming && Clock > 1.1f) { ++ShownCount; Clock = 0.f; if (OnTick) { OnTick(false); } }
		else if (ShownCount == Incoming && bTyped && ShownCount < Body.Num() && Clock > 0.6f) { ++ShownCount; Clock = 0.f; }
	}

	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent& E) override
	{
		if (E.GetKey() == EKeys::Escape) { return FReply::Unhandled(); }
		if (!E.IsRepeat()) { Key(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { Key(); return FReply::Handled(); }

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D G = Geo.GetLocalSize(), Size(400 * S, 820 * S), O(G.X * 0.68f - Size.X / 2, (G.Y - Size.Y) / 2);
		Box(Out, Layer, Geo, O - FVector2D(12, 12) * S, Size + FVector2D(24, 24) * S, &Body46, FLinearColor(0.02f, 0.02f, 0.02f, 1));
		Box(Out, Layer + 1, Geo, O, Size, &Screen38, FLinearColor(0.96f, 0.96f, 0.95f, 1));
		const FSlateFontInfo H = Sans(17 * S, "Bold"), F = Sans(16 * S);
		Text(Out, Layer + 2, Geo, O + FVector2D((Size.X - Measure(Contact, H).X) / 2, 40 * S), Contact, H, FLinearColor(0.1f, 0.1f, 0.1f));
		float Y = O.Y + 90 * S;
		for (int32 I = 0; I < ShownCount && I < Body.Num(); ++I)
		{
			const bool bMine = From[I].ToString() == TEXT("me");
			FString T = Body[I].ToString();
			if (bTyped && I == Body.Num() - 1) { T = T.Left(Typed) + (Typing() ? TEXT("|") : TEXT("")); }
			// wrap to the bubble's width by words
			TArray<FString> Words; T.ParseIntoArray(Words, TEXT(" "));
			TArray<FString> Rows; FString Row;
			for (const FString& W : Words)
			{
				const FString Try = Row.IsEmpty() ? W : Row + TEXT(" ") + W;
				if (Measure(FText::FromString(Try), F).X > 250 * S && !Row.IsEmpty()) { Rows.Add(Row); Row = W; } else { Row = Try; }
			}
			Rows.Add(Row);
			float BW = 0.f;
			for (const FString& R : Rows) { BW = FMath::Max(BW, float(Measure(FText::FromString(R), F).X)); }
			const float LineH = F.Size * 1.6f, BH = Rows.Num() * LineH + 18 * S;
			const float X = bMine ? O.X + Size.X - 22 * S - BW - 24 * S : O.X + 22 * S;
			Box(Out, Layer + 2, Geo, FVector2D(X, Y), FVector2D(BW + 24 * S, BH), &Bubble, bMine ? FLinearColor(0.16f, 0.45f, 0.95f) : FLinearColor(0.88f, 0.88f, 0.9f));
			for (int32 R = 0; R < Rows.Num(); ++R)
			{
				Text(Out, Layer + 3, Geo, FVector2D(X + 12 * S, Y + 9 * S + R * LineH), FText::FromString(Rows[R]), F, bMine ? FLinearColor::White : FLinearColor(0.08f, 0.08f, 0.08f));
			}
			Y += BH + 12 * S;
		}
		if (Complete())
		{
			const FText Hint = FText::FromString(TEXT("E"));
			Text(Out, Layer + 3, Geo, O + FVector2D(Size.X / 2 - 6 * S, Size.Y - 40 * S), Hint, Sans(14 * S, "Bold"), FLinearColor(0.4f, 0.4f, 0.4f));
		}
		return Layer + 4;
	}

private:
	FSlateRoundedBoxBrush Body46{FLinearColor::White, 46.f};
	FSlateRoundedBoxBrush Screen38{FLinearColor::White, 38.f};
	FSlateRoundedBoxBrush Bubble{FLinearColor::White, 16.f};
};

// =============================================================================================
/** Pause (menus-and-settings.md): Resume, Quit to title, Quit. */
class SPauseMenu : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SPauseMenu) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) {}
	TFunction<void(int32)> OnPick;
	int32 Sel = 0;
	TArray<FText> Items{FText::FromString(TEXT("Resume")), FText::FromString(TEXT("Quit to title")), FText::FromString(TEXT("Quit"))};

	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		if (K == EKeys::Escape) { if (OnPick) { OnPick(0); } }
		else if (IsUp(K)) { Sel = (Sel + Items.Num() - 1) % Items.Num(); }
		else if (IsDown(K)) { Sel = (Sel + 1) % Items.Num(); }
		else if (IsConfirm(K) && OnPick) { OnPick(Sel); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { if (OnPick) { OnPick(Sel); } return FReply::Handled(); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D G = Geo.GetLocalSize();
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(), &Flat, ESlateDrawEffect::None, FLinearColor(0, 0, 0, 0.68f));
		Text(Out, Layer + 1, Geo, FVector2D(G.X * 0.075f, G.Y * 0.4f), FText::FromString(TEXT("PAUSED")), Type(13 * S, TEXT("Medium"), 480), FLinearColor(Paper.R, Paper.G, Paper.B, 0.5f));
		DrawList(Out, Layer + 1, Geo, FVector2D(G.X * 0.075f, G.Y * 0.4f + 64 * S), CapsAll(Items), Sel, S, Type(16 * S, TEXT("Medium"), 300), Ink);
		return Layer + 4;
	}
private:
	FSlateColorBrush Flat{FLinearColor::White};
};

/** The title: the game's name on black glass; Continue, New game, Load, Quit; three slots (save-load.md). */
class STitleMenu : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(STitleMenu) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) { Refresh(); }

	enum class EPage : uint8 { Main, NewSlot, LoadSlot, Confirm };
	TFunction<void(bool /*bNew*/, int32 /*Slot*/)> OnStart;  // a new run in Slot, or that slot's run continued
	TFunction<void()> OnQuit;
	EPage Page = EPage::Main;
	int32 Sel = 0, PendingSlot = -1;
	float Alpha = 0.f;

	void Refresh()
	{
		for (int32 I = 0; I < UStoryState::SlotCount; ++I)
		{
			const ULSWSave* Save = UStoryState::Peek(I);
			SlotText[I] = Save ? FText::FromString(FString::Printf(TEXT("Slot %d · %s · %s"), I + 1, *Save->Title, *Save->SavedAt.ToString(TEXT("%d %b %H:%M"))))
				: FText::FromString(FString::Printf(TEXT("Slot %d · empty"), I + 1));
			bSlotUsed[I] = Save != nullptr;
		}
		Latest = UStoryState::Latest();
	}
	TArray<FText> Items() const
	{
		auto T = [](const TCHAR* S) { return FText::FromString(S); };
		switch (Page)
		{
		case EPage::Main:
		{
			TArray<FText> I;
			if (Latest >= 0) { I.Add(T(TEXT("Continue"))); }
			I.Add(T(TEXT("New game")));
			if (Latest >= 0) { I.Add(T(TEXT("Load"))); }
			I.Add(T(TEXT("Quit")));
			return I;
		}
		case EPage::Confirm: return {FText::FromString(FString::Printf(TEXT("Overwrite slot %d"), PendingSlot + 1)), T(TEXT("Back"))};
		default:
		{
			TArray<FText> I(SlotText, UStoryState::SlotCount);
			I.Add(T(TEXT("Back")));
			return I;
		}
		}
	}
	void Go(EPage P) { Page = P; Sel = 0; }
	void Pick()
	{
		const TArray<FText> I = Items();
		const FString Item = I.IsValidIndex(Sel) ? I[Sel].ToString() : FString();
		switch (Page)
		{
		case EPage::Main:
			if (Item == TEXT("Continue") && OnStart) { OnStart(false, Latest); }
			else if (Item == TEXT("New game")) { Go(EPage::NewSlot); }
			else if (Item == TEXT("Load")) { Go(EPage::LoadSlot); }
			else if (Item == TEXT("Quit") && OnQuit) { OnQuit(); }
			break;
		case EPage::NewSlot:
			if (Sel >= UStoryState::SlotCount) { Go(EPage::Main); }
			else if (bSlotUsed[Sel]) { PendingSlot = Sel; Go(EPage::Confirm); }  // destructive: confirm first
			else if (OnStart) { OnStart(true, Sel); }
			break;
		case EPage::LoadSlot:
			if (Sel >= UStoryState::SlotCount) { Go(EPage::Main); }
			else if (bSlotUsed[Sel] && OnStart) { OnStart(false, Sel); }
			break;
		case EPage::Confirm:
			if (Sel == 0 && OnStart) { OnStart(true, PendingSlot); } else { Go(EPage::NewSlot); }
			break;
		}
	}

	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		const int32 N = Items().Num();
		if (IsUp(K)) { Sel = (Sel + N - 1) % N; }
		else if (IsDown(K)) { Sel = (Sel + 1) % N; }
		else if (IsConfirm(K)) { Pick(); }
		else if ((K == EKeys::Escape || K == EKeys::Q || K == EKeys::Gamepad_FaceButton_Right) && Page != EPage::Main) { Go(EPage::Main); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { Pick(); return FReply::Handled(); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D G = Geo.GetLocalSize();
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(), &Flat, ESlateDrawEffect::None, FLinearColor(0.006f, 0.006f, 0.008f, 1));
		// the name once, as plain text (menus-and-settings.md Rule 4): spaced light capitals, the menu under it, all on the left
		const FText Name = FText::FromString(TEXT("LAST SEEN WELL"));
		const FSlateFontInfo NF = Type(34 * S, TEXT("Light"), 640);
		const float L = G.X * 0.075f, Y = G.Y * 0.4f;
		Text(Out, Layer + 1, Geo, FVector2D(L, Y), Name, NF, FLinearColor(Paper.R, Paper.G, Paper.B, 0.94f * Alpha));
		Rule(Out, Layer + 1, Geo, FVector2D(L, Y + 82 * S), 28 * S, 1.f * S, FLinearColor(Paper.R, Paper.G, Paper.B, 0.4f * Alpha));
		DrawList(Out, Layer + 1, Geo, FVector2D(L, Y + 118 * S), CapsAll(Items()), Sel, S, Type(16 * S, TEXT("Medium"), 300), Ink, -1.f, Alpha);
		return Layer + 4;
	}
private:
	FText SlotText[UStoryState::SlotCount];
	bool bSlotUsed[UStoryState::SlotCount] = {};
	int32 Latest = -1;
	FSlateColorBrush Flat{FLinearColor::White};
};

// =============================================================================================
AStoryChapter::AStoryChapter()
{
	PrimaryActorTick.bCanEverTick = true;
}

bool AStoryChapter::Holds(const UObject* Context, const TArray<FStoryCondition>& Conditions)
{
	const UStoryState* Story = UStoryState::Of(Context);
	for (const FStoryCondition& C : Conditions)
	{
		const bool bEqual = Story && Story->Get(C.Key) == C.Value;
		if (bEqual == C.bNegate) { return false; }
	}
	return true;
}

void AStoryChapter::BeginPlay()
{
	Super::BeginPlay();
	bAutoPlay = FParse::Param(FCommandLine::Get(), TEXT("PrologueAutoPlay"));
	Caption = SNew(SCaption);
	ChoiceScreen = SNew(SChoiceScreen);
	PhoneScreen = SNew(SPhoneScreen);
	ChoiceScreen->OnChoose = [this](int32 I) { OnChosen(I); };
	PhoneScreen->OnDone = [this] { HideWidget(PhoneScreen); Next(); };
	PhoneScreen->OnTick = [this](bool bTyped) { LSWSound::Play2D(this, bTyped ? TEXT("sfx_tick") : TEXT("sfx_buzz"), bTyped ? 0.5f : 0.35f, bTyped ? FMath::FRandRange(0.94f, 1.06f) : 1.f); };
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Caption.ToSharedRef(), 20); }
	if (UStoryState* Story = UStoryState::Of(this)) { Story->SaveAt(UGameplayStatics::GetCurrentLevelName(this), ChapterTitle.ToString()); }  // autosave at the chapter's start
	if (Player) { Player->SetPlayable(false); }
	Score = LSWSound::Score(this, Music);
	LSWSound::RecordStart(this);
	Enter(0);
}

void AStoryChapter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	HideWidget(Caption);
	HideWidget(ChoiceScreen);
	HideWidget(PhoneScreen);
	LSWSound::RecordStop(this);
	Super::EndPlay(EndPlayReason);
}

void AStoryChapter::ShowWidget(TSharedPtr<SWidget> W, bool bFocus)
{
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(W.ToSharedRef(), 15); }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && bFocus)
	{
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(W);
		PC->SetInputMode(Mode);
		PC->SetShowMouseCursor(true);
	}
}

void AStoryChapter::HideWidget(TSharedPtr<SWidget> W)
{
	if (W && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(W.ToSharedRef()); }
	if (W && W != Caption)
	{
		if (APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr) { PC->SetInputMode(FInputModeGameOnly()); PC->SetShowMouseCursor(false); }
	}
}

void AStoryChapter::SetView(AActor* Camera)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	AActor* Target = Camera ? Camera : static_cast<AActor*>(Player.Get());
	if (Target && PC->GetViewTarget() != Target) { PC->SetViewTargetWithBlend(Target, bCurtainDown ? 0.f : 0.8f); }
}

void AStoryChapter::Apply(const TArray<FStoryEffect>& Effects)
{
	UStoryState* Story = UStoryState::Of(this);
	if (!Story) { return; }
	for (const FStoryEffect& E : Effects)
	{
		if (!E.Key.IsNone()) { Story->Set(E.Key, E.Value); }
		if (!E.Metric.IsNone() && E.Delta != 0.f) { Story->AddMetric(E.Metric, E.Delta); }
	}
}

void AStoryChapter::Jump(FName Label)
{
	const int32 I = Beats.IndexOfByPredicate([Label](const FStoryBeat& B) { return B.Label == Label; });
	if (I == INDEX_NONE) { UE_LOG(LogStoryChapter, Error, TEXT("no beat labelled %s"), *Label.ToString()); Next(); return; }
	Enter(I);
}

void AStoryChapter::Enter(int32 Index)
{
	Current = Index;
	while (Beats.IsValidIndex(Current) && !Holds(this, Beats[Current].Requires)) { ++Current; }
	BeatTime = 0.f;
	LineIndex = -1;
	LineClock = 0.f;
	bUsed = false;
	PendingGoto = NAME_None;
	if (!Beats.IsValidIndex(Current))
	{
		FStoryBeat End;
		End.Kind = EStoryBeatKind::End;
		Beats.Add(End);  // falling off the end is the end
		Current = Beats.Num() - 1;
	}
	const FStoryBeat& B = Beats[Current];
	for (AActor* A : B.Show) { if (A) { A->SetActorHiddenInGame(false); } }
	for (AActor* A : B.Hide) { if (A) { A->SetActorHiddenInGame(true); } }
	UE_LOG(LogStoryChapter, Display, TEXT("beat %d %s"), Current, *UEnum::GetValueAsString(B.Kind));

	switch (B.Kind)
	{
	case EStoryBeatKind::Use:
		if (!B.Target || !B.Target->IsUsable()) { Apply(B.Effects); Next(); return; }
		B.Target->OnUsed.AddUObject(this, &AStoryChapter::OnTargetUsed);
		SetView(nullptr);
		if (Player) { Player->SetPlayable(true); Player->SetPreferredFocus(B.Target); }
		break;
	case EStoryBeatKind::Lines:
		if (Player) { Player->SetPlayable(false); }
		SetView(B.Camera);
		Apply(B.Effects);
		break;
	case EStoryBeatKind::Choice:
	{
		if (Player) { Player->SetPlayable(false); }
		SetView(B.Camera);
		TArray<FText> Labels;
		TArray<bool> HoldFlags;
		for (const FStoryOption& O : B.Options) { if (Holds(this, O.Requires)) { Labels.Add(O.Label); HoldFlags.Add(O.bHold); } }
		if (Labels.Num() == 0) { Next(); return; }
		int32 Silence = -1;
		if (B.Options.IsValidIndex(B.SilenceOption))
		{
			Silence = Labels.IndexOfByPredicate([&](const FText& L) { return L.EqualTo(B.Options[B.SilenceOption].Label); });
		}
		ChoiceScreen->Open(B.Text, Labels, HoldFlags, B.bAegis, B.Timer, Silence);
		ShowWidget(ChoiceScreen, true);
		break;
	}
	case EStoryBeatKind::Phone:
	{
		if (Player) { Player->SetPlayable(false); }
		SetView(B.Camera);
		TArray<FText> From, Body;
		for (const FStoryLine& L : B.Lines) { if (Holds(this, L.Requires)) { From.Add(L.Speaker); Body.Add(L.Text); } }
		if (Body.Num() == 0) { Next(); return; }
		PhoneScreen->Open(B.Text, From, Body, B.bTyped);
		ShowWidget(PhoneScreen, true);
		break;
	}
	case EStoryBeatKind::Effect:
		Apply(B.Effects);
		Next();
		return;
	case EStoryBeatKind::Goto:
		Jump(B.Goto);
		return;
	case EStoryBeatKind::FixBands:
		if (UStoryState* Story = UStoryState::Of(this)) { Story->FixBands(); }
		Next();
		return;
	case EStoryBeatKind::Card:
		Caption->Card = B.Text;
		Caption->CardAlpha = 0.f;
		if (Player) { Player->SetPlayable(false); }
		break;
	default:
		if (Player) { Player->SetPlayable(false); }
		break;
	}
}

void AStoryChapter::OnTargetUsed(AInteractable* Used)
{
	if (Beats.IsValidIndex(Current) && Beats[Current].Kind == EStoryBeatKind::Use && Beats[Current].Target == Used) { bUsed = true; }
}

void AStoryChapter::OnChosen(int32 Option)
{
	HideWidget(ChoiceScreen);
	LSWSound::Play2D(this, TEXT("sfx_use"), 0.45f);
	const FStoryBeat& B = Beats[Current];
	int32 Seen = -1;
	for (const FStoryOption& O : B.Options)
	{
		if (!Holds(this, O.Requires) || ++Seen != Option) { continue; }
		UE_LOG(LogStoryChapter, Display, TEXT("chose \"%s\""), *O.Label.ToString());
		Apply(O.Effects);
		PendingGoto = O.Goto.IsNone() ? FName(TEXT("__next")) : O.Goto;
		if (!O.Reply.IsEmpty())
		{
			Caption->Speaker = FText::GetEmpty();
			Caption->Line = O.Reply;
			const float Spoken = LSWSound::Speak(this, FText::FromName(Pov), O.Reply, Voice);
			LineShown = FMath::Max(FMath::Clamp(1.2f + 0.05f * O.Reply.ToString().Len(), 1.5f, 8.0f), Spoken + 0.3f);
			LineClock = 0.f;
			LineIndex = 0;
		}
		return;
	}
}

void AStoryChapter::Shot(const FString& Name)
{
	if (!bAutoPlay || ShotCount > 24) { return; }
	bool bTaken = false;
	ShotsTaken.Add(FString::Printf(TEXT("%d_%s"), Current, *Name), &bTaken);
	if (bTaken) { return; }  // once per beat
	FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s_%02d_%s"), *UGameplayStatics::GetCurrentLevelName(this), ShotCount++, *Name), true, false);
}

void AStoryChapter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Caption || !Beats.IsValidIndex(Current)) { return; }
	BeatTime += DeltaSeconds;
	const FStoryBeat& B = Beats[Current];
	LSWSound::Ride(Score, Caption->Curtain);
	// the shade under the lines holds through a run of lines (the choice screen shades its own options), then eases off
	const bool bWords = B.Kind == EStoryBeatKind::Lines;
	Caption->Scrim = FMath::FInterpConstantTo(Caption->Scrim, bWords ? 1.f : 0.f, DeltaSeconds, bWords ? 3.f : 1.2f);
	auto CurtainTo = [this](float Target, float Seconds, float T)
	{
		const float From = Target > 0.5f ? 0.f : 1.f;
		Caption->Curtain = FMath::Lerp(From, Target, FMath::Clamp(T / Seconds, 0.f, 1.f));
		bCurtainDown = Caption->Curtain > 0.99f;
	};

	switch (B.Kind)
	{
	case EStoryBeatKind::Card:
	{
		// down (if up), the card (chapter-and-scene-flow.md Formula 3, shortened), up unless another card or the end follows
		const float Down = Caption->Curtain > 0.99f && BeatTime < 0.05f ? 0.f : 0.8f;
		const float T = BeatTime - Down;
		if (BeatTime < Down) { CurtainTo(1.f, Down, BeatTime); break; }
		Caption->Curtain = 1.f;
		const float CardT = 0.4f + 1.4f + 2.6f + 1.0f;
		Caption->CardAlpha = FMath::Clamp(FMath::Min((T - 0.4f) / 1.4f, (CardT - T) / 1.0f), 0.f, 1.f);
		if (T > 2.0f) { Shot(TEXT("card")); }
		const bool bKeepDown = Beats.IsValidIndex(Current + 1) && (Beats[Current + 1].Kind == EStoryBeatKind::Card || Beats[Current + 1].Kind == EStoryBeatKind::End);
		if (T > CardT)
		{
			if (bKeepDown) { Next(); break; }
			CurtainTo(0.f, 1.2f, T - CardT);
			if (T > CardT + 1.2f) { Next(); }
		}
		break;
	}
	case EStoryBeatKind::Use:
		if (Caption->Curtain > 0.f) { CurtainTo(0.f, 1.0f, BeatTime); }
		if (bUsed) { if (Player) { Player->SetPlayable(false); } Apply(B.Effects); Next(); break; }
		if (bAutoPlay) { AutoPlay(DeltaSeconds); }
		break;

	case EStoryBeatKind::Lines:
	{
		if (Caption->Curtain > 0.f) { CurtainTo(0.f, 1.0f, BeatTime); }
		LineClock += DeltaSeconds;
		const FStoryLine* L = B.Lines.IsValidIndex(LineIndex) ? &B.Lines[LineIndex] : nullptr;
		if (L)
		{
			Caption->LineAlpha = FMath::Clamp(FMath::Min(LineClock * 5.f, (LineShown - LineClock) * 5.f), 0.f, 1.f);
			if (LineClock > 1.0f && LineClock - DeltaSeconds <= 1.0f) { Shot(TEXT("line")); }
			if (LineClock <= LineShown) { break; }
		}
		int32 NextLine = LineIndex + 1;
		while (B.Lines.IsValidIndex(NextLine) && !Holds(this, B.Lines[NextLine].Requires)) { ++NextLine; }
		if (!B.Lines.IsValidIndex(NextLine)) { Caption->LineAlpha = 0.f; if (LineClock > LineShown + 0.6f) { Next(); } break; }
		Caption->LineAlpha = 0.f;
		if (LineClock > LineShown + B.Lines[NextLine].Pause)
		{
			LineIndex = NextLine;
			LineClock = 0.f;
			const FStoryLine& N = B.Lines[NextLine];
			for (AActor* A : N.Show) { if (A) { A->SetActorHiddenInGame(false); } }
			for (AActor* A : N.Hide) { if (A) { A->SetActorHiddenInGame(true); } }
			Caption->Speaker = N.Speaker;
			Caption->Line = N.Text;
			const float Spoken = LSWSound::Speak(this, N.Speaker, N.Text, Voice);  // voice.md: the clip sets the line's time
			LineShown = FMath::Max(FMath::Clamp(1.2f + 0.05f * N.Text.ToString().Len(), 1.5f, 8.0f), Spoken + 0.3f);  // dialogue-and-choices.md line_time
		}
		break;
	}
	case EStoryBeatKind::Choice:
		if (Caption->Curtain > 0.f) { CurtainTo(0.f, 1.0f, BeatTime); }
		if (PendingGoto.IsNone())
		{
			ChoiceScreen->Update(DeltaSeconds);
			if (BeatTime > 1.2f && BeatTime - DeltaSeconds <= 1.2f) { Shot(B.bAegis ? TEXT("aegis") : TEXT("choice")); }
			if (bAutoPlay) { AutoPlay(DeltaSeconds); }
			break;
		}
		// the reply, then on
		LineClock += DeltaSeconds;
		Caption->LineAlpha = LineIndex == 0 ? FMath::Clamp(FMath::Min(LineClock * 5.f, (LineShown - LineClock) * 5.f), 0.f, 1.f) : 0.f;
		if (LineIndex != 0 || LineClock > LineShown + 0.4f)
		{
			Caption->LineAlpha = 0.f;
			const FName G = PendingGoto;
			if (G == FName(TEXT("__next"))) { Next(); } else { Jump(G); }
		}
		break;

	case EStoryBeatKind::Phone:
		if (Caption->Curtain > 0.f) { CurtainTo(0.f, 1.0f, BeatTime); }
		PhoneScreen->Update(DeltaSeconds);
		if (PhoneScreen->Complete() && BeatTime > 1.f) { Shot(TEXT("phone")); }
		if (bAutoPlay) { AutoPlay(DeltaSeconds); }
		break;

	case EStoryBeatKind::Teleport:
		if (BeatTime < 0.8f) { CurtainTo(1.f, 0.8f, BeatTime); break; }
		if (BeatTime - DeltaSeconds < 0.8f && Player && B.TeleportTo)
		{
			Player->CameraArm->bEnableCameraLag = false;
			Player->SetActorLocationAndRotation(B.TeleportTo->GetActorLocation(), FRotator(0, B.TeleportTo->GetActorRotation().Yaw, 0), false, nullptr, ETeleportType::TeleportPhysics);
			if (AController* C = Player->GetController()) { C->SetControlRotation(FRotator(-10, B.TeleportTo->GetActorRotation().Yaw, 0)); }
			SetView(nullptr);
		}
		if (BeatTime > 1.0f) { Player ? Player->CameraArm->bEnableCameraLag = true : false; CurtainTo(0.f, 1.0f, BeatTime - 1.0f); }
		if (BeatTime > 2.0f) { Next(); }
		break;

	case EStoryBeatKind::End:
		CurtainTo(1.f, 1.0f, BeatTime);
		if (BeatTime > 1.3f && !bLeaving)
		{
			bLeaving = true;
			LSWOpenLevel(this, B.NextLevel.IsNone() ? FName(TEXT("Title")) : B.NextLevel);
		}
		break;

	default:
		break;
	}
}

void AStoryChapter::AutoPlay(float DeltaSeconds)
{
	const FStoryBeat& B = Beats[Current];
	switch (B.Kind)
	{
	case EStoryBeatKind::Use:
	{
		if (!Player || !B.Target || BeatTime < 1.0f) { return; }
		const FVector To = B.Target->GetActorLocation() - Player->GetActorLocation();
		const bool bWalking = Player->GetFocus() != B.Target && To.Size2D() > 75.f && BeatTime < 60.f;
		// walk the navmesh path (rooms, doorways), planned at the beat's start, again while there is none,
		// and again from where she stands if she has stalled against something on the way
		const bool bStalled = bWalking && BeatTime - PlannedAt > 3.f && Player->GetVelocity().Size2D() < 5.f;
		if (PathFor != Current || (Path.Num() == 0 && BeatTime - PlannedAt > 2.f) || bStalled)
		{
			PathFor = Current;
			PlannedAt = BeatTime;
			Path.Reset();
			PathIndex = 0;
			if (UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))
			{
				// aim for the floor beside the target: a tall query snaps a mug to the navmesh on the tabletop, an unreachable island
				const FVector T = B.Target->GetActorLocation();
				const FVector Floor(T.X, T.Y, Player->GetActorLocation().Z - Player->GetSimpleCollisionHalfHeight());
				FNavLocation Goal;
				if (Nav->ProjectPointToNavigation(Floor, Goal, FVector(150, 150, 40)) || Nav->ProjectPointToNavigation(T, Goal, FVector(150, 150, 300)))
				{
					if (UNavigationPath* P = Nav->FindPathToLocationSynchronously(GetWorld(), Player->GetActorLocation(), Goal.Location); P && P->IsValid())
					{
						Path = P->PathPoints;
						UE_LOG(LogStoryChapter, Log, TEXT("autoplay: path to %s: goal %s, %d points, partial %d"),
							*B.Target->GetActorNameOrLabel(), *Goal.Location.ToCompactString(), Path.Num(), P->IsPartial() ? 1 : 0);
					}
				}
			}
		}
		// a corner counts once she is within 20 cm of it (less than the 30 cm the navmesh keeps from walls, so she
		// never turns inside a corner), or once she has walked past it along the leg that leads to it
		auto Reached = [this](int32 I)
		{
			const FVector At = Player->GetActorLocation();
			if (FVector::Dist2D(Path[I], At) < 20.f) { return true; }
			return I > 0 && FVector::DotProduct((At - Path[I]).GetSafeNormal2D(), (Path[I] - Path[I - 1]).GetSafeNormal2D()) > 0.f;
		};
		while (Path.IsValidIndex(PathIndex) && Reached(PathIndex)) { ++PathIndex; }
		const FVector Aim = Path.IsValidIndex(PathIndex) ? Path[PathIndex] - Player->GetActorLocation() : To;
		if (bWalking) { Player->SetAutopilotMove(Aim); return; }  // in reach and facing it: use it, as a player would
		Player->SetAutopilotMove(FVector::ZeroVector);
		Player->SetActorRotation(FRotator(0, To.Rotation().Yaw, 0));
		if (AController* C = Player->GetController()) { C->SetControlRotation(FRotator(-12, To.Rotation().Yaw, 0)); }
		if (Player->GetFocus() == B.Target && !Player->IsHolding()) { Shot(TEXT("use")); Player->PressUse(); }
		if (BeatTime > 70.f)
		{
			const AActor* F = Player->GetFocus();
			UE_LOG(LogStoryChapter, Warning, TEXT("autoplay: could not use %s (player at %s, %.0f cm away, dz %.0f, path %d/%d, focus %s)"),
				*B.Target->GetActorNameOrLabel(), *Player->GetActorLocation().ToCompactString(), To.Size2D(), To.Z, PathIndex, Path.Num(), F ? *F->GetActorNameOrLabel() : TEXT("none"));
			B.Target->Use();
		}
		return;
	}
	case EStoryBeatKind::Choice:
		if (BeatTime > 2.0f && ChoiceScreen->HoldClock < 0.f && !ChoiceScreen->bDone)
		{
			// -PickLast takes the other road through every choice
			ChoiceScreen->Sel = FParse::Param(FCommandLine::Get(), TEXT("PickLast")) ? ChoiceScreen->Labels.Num() - 1 : 0;
			if (ChoiceScreen->Silence == ChoiceScreen->Sel && ChoiceScreen->Labels.Num() > 1) { ChoiceScreen->Sel = 1 - FMath::Min(ChoiceScreen->Sel, 1); }
			ChoiceScreen->Shown = 1.f;
			ChoiceScreen->Press();
		}
		return;
	case EStoryBeatKind::Phone:
		if (BeatTime > 0.3f) { PhoneScreen->Clock += DeltaSeconds; PhoneScreen->Key(); }
		return;
	default:
		return;
	}
}

// =============================================================================================
ALSWGameMode::ALSWGameMode()
{
	DefaultPawnClass = nullptr;  // every chapter places its own POV character
	PlayerControllerClass = ALSWPlayerController::StaticClass();
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;  // only with -LSWPerf
}

void ALSWGameMode::BeginPlay()
{
	Super::BeginPlay();
	if (FAudioDevice* Device = GetWorld()->GetAudioDeviceRaw()) { Device->SetTransientPrimaryVolume(FMath::Pow(10.f, MixGainDb / 20.f)); }
	bPerf = FParse::Param(FCommandLine::Get(), TEXT("LSWPerf"));
	GapNext = UGameplayStatics::ParseOption(OptionsString, TEXT("lswnext"));
	SetActorTickEnabled(bPerf || !GapNext.IsEmpty());
	if (bPerf) { ShotHandle = FScreenshotRequest::OnScreenshotRequestProcessed().AddWeakLambda(this, [this] { bShotFrame = true; }); }
}

void LSWOpenLevel(const UObject* WorldContext, FName Next)
{
	UGameplayStatics::OpenLevel(WorldContext, TEXT("/Engine/Maps/Entry"), true, TEXT("game=/Script/LastSeenWell.LSWGameMode?lswnext=") + Next.ToString());
}

void ALSWGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	// Vulkan frees a released resource 2 frames after its last use (GVulkanNumFramesToWaitForResourceDelete); 10 is margin.
	if (!GapNext.IsEmpty())
	{
		if (++GapFrames >= 10) { UGameplayStatics::OpenLevel(this, FName(*GapNext)); GapNext.Empty(); }
		return;
	}
	PerfAge += DeltaSeconds;
	const bool bShot = bShotFrame;
	bShotFrame = false;
	if (PerfAge < 3.f || bShot) { return; }  // the map's first seconds are loading and shader warm-up, not play
	const float Ms = DeltaSeconds * 1000.f;
	for (FPerf* P : {&Window, &Map})
	{
		P->Frames++;
		P->Ms += Ms;
		P->Game += FPlatformTime::ToMilliseconds(GGameThreadTime);
		P->Render += FPlatformTime::ToMilliseconds(GRenderThreadTime);
		P->Gpu += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0));
		P->Worst = FMath::Max(P->Worst, Ms);
		P->Hitches += Ms > 50.f ? 1 : 0;
	}
	if (Ms > 50.f)  // which thread the slow frame was on; the log lines just before it say what the game did
	{
		UE_LOGF(LogTemp, Display, "LSWPerf hitch %.0f ms game=%.1f render=%.1f gpu=%.1f", Ms, FPlatformTime::ToMilliseconds(GGameThreadTime),
			FPlatformTime::ToMilliseconds(GRenderThreadTime), FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0)));
	}
	PeakUsedMB = FMath::Max<uint64>(PeakUsedMB, FPlatformMemory::GetStats().UsedPhysical / (1024 * 1024));
	if (Window.Ms >= 5000.0) { LogPerf(TEXT("window"), Window); Window = FPerf(); }
}

void ALSWGameMode::EndPlay(const EEndPlayReason::Type Reason)
{
	if (bPerf && Map.Frames > 0) { LogPerf(TEXT("map"), Map); }
	FScreenshotRequest::OnScreenshotRequestProcessed().Remove(ShotHandle);
	Super::EndPlay(Reason);
}

void ALSWGameMode::LogPerf(const TCHAR* Kind, const FPerf& P) const
{
	const double N = FMath::Max(1, P.Frames);
	UE_LOGF(LogTemp, Display, "LSWPerf %ls map=%ls frames=%d fps=%.1f frame=%.2f worst=%.1f hitches=%d game=%.2f render=%.2f gpu=%.2f mem=%lluMB peak=%lluMB",
		Kind, *GetWorld()->GetMapName(), P.Frames, 1000.0 * N / FMath::Max(1.0, P.Ms), P.Ms / N, P.Worst, P.Hitches,
		P.Game / N, P.Render / N, P.Gpu / N, (unsigned long long)(FPlatformMemory::GetStats().UsedPhysical / (1024 * 1024)), (unsigned long long)PeakUsedMB);
}

void ALSWPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	FInputKeyBinding& B = InputComponent->BindKey(EKeys::Escape, IE_Pressed, this, &ALSWPlayerController::TogglePause);
	B.bExecuteWhenPaused = true;
	FInputKeyBinding& G = InputComponent->BindKey(EKeys::Gamepad_Special_Right, IE_Pressed, this, &ALSWPlayerController::TogglePause);
	G.bExecuteWhenPaused = true;
}

void ALSWPlayerController::TogglePause()
{
	if (UGameplayStatics::GetCurrentLevelName(this) == TEXT("Title")) { return; }
	if (Menu)
	{
		if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Menu.ToSharedRef()); }
		Menu.Reset();
		SetPause(false);
		SetInputMode(FInputModeGameOnly());
		SetShowMouseCursor(false);
		return;
	}
	Menu = SNew(SPauseMenu);
	Menu->OnPick = [this](int32 Pick)
	{
		if (Pick == 0) { TogglePause(); return; }
		SetPause(false);
		if (Pick == 1) { LSWOpenLevel(this, TEXT("Title")); }
		else { FPlatformMisc::RequestExit(false); }
	};
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Menu.ToSharedRef(), 50); }
	SetPause(true);
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Menu);
	SetInputMode(Mode);
	SetShowMouseCursor(true);
}

void ALSWPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Menu && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Menu.ToSharedRef()); }
	Menu.Reset();
	Super::EndPlay(EndPlayReason);
}

// =============================================================================================
ATitleDirector::ATitleDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ATitleDirector::BeginPlay()
{
	Super::BeginPlay();
	Menu = SNew(STitleMenu);
	Score = LSWSound::Score(this, TEXT("mus_title"));
	LSWSound::RecordStart(this);
	Menu->OnQuit = [] { FPlatformMisc::RequestExit(false); };
	Menu->OnStart = [this](bool bNew, int32 Slot)
	{
		if (bStarted || Menu->Alpha < 0.9f) { return; }
		UStoryState* Story = UStoryState::Of(this);
		if (!Story) { return; }
		bStarted = true;
		FString Level;
		if (!bNew && Story->Load(Slot, Level)) { LSWOpenLevel(this, FName(*Level)); return; }
		Story->Reset();
		Story->SetSlot(Slot);
		LSWOpenLevel(this, FirstLevel);
	};
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->AddViewportWidgetContent(Menu.ToSharedRef(), 30); }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(Menu);
		PC->SetInputMode(Mode);
		PC->SetShowMouseCursor(true);
	}
}

void ATitleDirector::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Menu && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Menu.ToSharedRef()); }
	LSWSound::RecordStop(this);
	Super::EndPlay(EndPlayReason);
}

void ATitleDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;
	if (Menu) { Menu->Alpha = FMath::Clamp(Clock / 1.5f, 0.f, 1.f); }
	LSWSound::Ride(Score, 1.f - FMath::Clamp(Clock / 4.f, 0.f, 1.f));  // the piece rises slower than the name
	if (FParse::Param(FCommandLine::Get(), TEXT("PrologueAutoPlay")) && Clock > 2.5f && !bStarted && Menu)
	{
		// self-play: a new run in slot 1 (or -Continue the latest)
		if (Clock < 2.6f) { FScreenshotRequest::RequestScreenshot(TEXT("title"), true, false); }
		if (Clock > 3.0f)
		{
			const bool bContinue = FParse::Param(FCommandLine::Get(), TEXT("Continue")) && UStoryState::Latest() >= 0;
			Menu->OnStart(!bContinue, bContinue ? UStoryState::Latest() : 0);
		}
	}
}
