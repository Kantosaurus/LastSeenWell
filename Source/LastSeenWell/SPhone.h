#pragma once

#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Math/RandomStream.h"
#include "Widgets/SLeafWidget.h"

class UTexture;

/** Pacing for the stroke sequence (design/quick-specs/prologue-stroke-sequence-2026-11-08.md). */
struct FPhoneTiming
{
	float StartDelay = 2.f;       // looking at the mirror before her thumb moves
	float TypeInterval = 0.11f;   // seconds per character at the start
	float TypeSlowdown = 2.2f;    // the interval is this many times longer by the last character
	float EllipsisPause = 0.9f;   // extra hesitation after each "…"
	int32 SlipCount = 2;          // wrong neighbouring letters typed, then deleted
	float MissDelay = 1.f;        // between the taps after "I'll"
	float SlumpDelay = 2.f;       // from the send to her slump
	float SlumpDuration = 2.5f;   // how long she takes to reach the floor
	float GlassBrightness = 0.08f;
};

enum class EPhoneStage : uint8 { Typing, Suggest, Sent, Slump, Dimming, Glass, Title };

/**
 * Rhea's mother's phone in the "21:52" prologue, drawn over the whole viewport. It plays
 * itself: the message types (slowing, slipping), two taps miss the suggestions and the third
 * sends, she drops the phone, and it is seen again on the floor as it dims to black glass.
 * Player input is swallowed; Escape passes through.
 */
class SPhone : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SPhone) {}
		/** Her reflection, shown on the screen once it has gone black. */
		SLATE_ARGUMENT(UTexture*, GlassTexture)
		SLATE_ARGUMENT(FPhoneTiming, Timing)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);

	TFunction<void(float)> OnProgress;     // 0..1 through the message
	TFunction<void(float)> OnScreenLight;  // 1 lit .. 0 dark
	TFunction<void()> OnSlump;             // she has dropped the phone
	TFunction<void()> OnFloor;             // cut to the phone lying on the floor
	TFunction<void()> OnGlass;             // the screen has just gone black

	EPhoneStage GetStage() const { return Stage; }
	float GetStageTime() const { return StageTime; }
	int32 GetTyped() const { return Typed; }

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply OnMouseButtonDown(const FGeometry& MyGeometry, const FPointerEvent& MouseEvent) override;
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
		FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	struct FTapMark { FVector2f Pos; float Age; };

	EActiveTimerReturnType Advance(double InCurrentTime, float InDeltaTime);
	void AdvanceTyping();
	void TypeNext();
	void Tap(int32 Index);
	void SetStage(EPhoneStage NewStage);
	FGeometry PhoneGeometry(const FGeometry& Allotted) const;
	TArray<FString> Wrap(const FString& Text, const FSlateFontInfo& Font, float MaxWidth) const;

	FPhoneTiming Timing;
	FRandomStream Jitter{2152};  // fixed seed: every run types with the same rhythm
	EPhoneStage Stage = EPhoneStage::Typing;
	float StageTime = 0.f;
	float Time = 0.f;
	float NextKeyAt = 0.f;
	int32 Typed = 0;
	int32 Taps = 0;
	TArray<int32> SlipAt;   // message indices where a wrong letter goes in first
	TCHAR SlipChar = 0;     // the wrong letter on screen, 0 when none
	float SlipDeleteAt = 0.f;
	TCHAR FlashChar = 0;
	float FlashAge = 1.f;
	TArray<FTapMark> Marks;

	FSlateRoundedBoxBrush BodyBrush{FLinearColor::White, 46.f};
	FSlateRoundedBoxBrush ScreenBrush{FLinearColor::White, 38.f};
	FSlateRoundedBoxBrush GlassBrush{FLinearColor::White, 32.f};  // texture set in Construct
	FSlateRoundedBoxBrush BubbleBrush{FLinearColor::White, 18.f};
	FSlateRoundedBoxBrush KeyBrush{FLinearColor::White, 6.f};
	FSlateRoundedBoxBrush KeyboardBrush{FLinearColor::White, FVector4(0.f, 0.f, 38.f, 38.f)};  // bottom corners follow the screen
	FSlateRoundedBoxBrush PillBrush{FLinearColor::White, 0.f};  // rounded to half its height in Construct
	FSlateColorBrush FlatBrush{FLinearColor::White};
	bool bHasGlass = false;
};
