#include "SPhone.h"
#include "ChapterUI.h"

#include "Engine/Texture.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FString Message = TEXT("face feels funny… don't fuss… finish your shift, love, I'll");
	const TCHAR* Suggestions[] = {TEXT("be"), TEXT("call"), TEXT("ring")};
	const TCHAR* KeyRows[] = {TEXT("qwertyuiop"), TEXT("asdfghjkl"), TEXT("zxcvbnm")};

	// Everything below is laid out in phone space: a 360 x 760 handset, screen inset by 10.
	constexpr float PhoneW = 360.f, PhoneH = 760.f;
	constexpr float BarTop = 520.f, BarH = 40.f;   // predictive bar
	constexpr float KeysTop = 566.f, KeyH = 40.f, KeyGap = 6.f;
	constexpr float ComposeBottom = 508.f, ComposeL = 22.f, ComposeR = 292.f;
	const FVector2f SendCenter(322.f, ComposeBottom - 18.f);
	const float SlotCenterX[] = {66.f, 180.f, 294.f};
	constexpr float DropTime = 0.4f;     // the on-screen phone falls out of frame
	constexpr float SlipHold = 0.5f;     // a wrong letter stays this long before it is deleted

	const FLinearColor Ink = FLinearColor::FromSRGBColor(FColor(17, 17, 19));
	const FLinearColor Grey = FLinearColor::FromSRGBColor(FColor(142, 142, 147));
	const FLinearColor Blue = FLinearColor::FromSRGBColor(FColor(47, 124, 246));
	const FLinearColor KeyboardBg = FLinearColor::FromSRGBColor(FColor(209, 211, 217));
	const FLinearColor SpecialKey = FLinearColor::FromSRGBColor(FColor(171, 176, 188));

	FSlateFontInfo Font(const char* Typeface, int32 Size) { return FCoreStyle::GetDefaultFontStyle(Typeface, Size); }

	/** The key beside C on the keyboard, for a slipping thumb. */
	TCHAR Neighbour(TCHAR C)
	{
		C = FChar::ToLower(C);
		for (const TCHAR* Row : KeyRows)
		{
			const FString Keys = Row;
			const int32 i = Keys.Find(FString::Chr(C));
			if (i != INDEX_NONE) { return Keys[i + 1 < Keys.Len() ? i + 1 : i - 1]; }
		}
		return TEXT('n');
	}
}

void SPhone::Construct(const FArguments& InArgs)
{
	Timing = InArgs._Timing;
	PillBrush.OutlineSettings.RoundingType = ESlateBrushRoundingType::HalfHeightRadius;
	if (InArgs._GlassTexture)
	{
		GlassBrush.SetResourceObject(InArgs._GlassTexture);
		bHasGlass = true;
	}
	// spread the slips through the message, each on a letter
	for (int32 k = 1; k <= Timing.SlipCount; ++k)
	{
		int32 i = Message.Len() * k / (Timing.SlipCount + 1);
		while (i < Message.Len() && !FChar::IsAlpha(Message[i])) { ++i; }
		if (i < Message.Len()) { SlipAt.Add(i); }
	}
	NextKeyAt = Timing.StartDelay;
	RegisterActiveTimer(0.f, FWidgetActiveTimerDelegate::CreateSP(this, &SPhone::Advance));
}

EActiveTimerReturnType SPhone::Advance(double, float SlateDt)
{
	// Slate's clock is real time; on a fixed game clock (-benchmark -fps=30, the trailer capture) a saved frame takes far
	// longer than its 1/30 s, and the phone raced ahead of the scene (the slump skipped). Keep it on the game's step then.
	const float Dt = FApp::UseFixedTimeStep() ? float(FApp::GetDeltaTime()) : SlateDt;
	Time += Dt;
	StageTime += Dt;
	FlashAge += Dt;
	for (FTapMark& M : Marks) { M.Age += Dt; }
	Marks.RemoveAll([](const FTapMark& M) { return M.Age > 0.6f; });

	switch (Stage)
	{
	case EPhoneStage::Typing:
		AdvanceTyping();
		break;
	case EPhoneStage::Suggest:
		// her right hand has stopped answering: two taps land beside the words, the third on Send
		if (StageTime > Timing.MissDelay * (Taps + 1)) { Tap(Taps); }
		break;
	case EPhoneStage::Sent:
		if (StageTime > Timing.SlumpDelay) { SetStage(EPhoneStage::Slump); }
		break;
	case EPhoneStage::Slump:
		if (StageTime > Timing.SlumpDuration + 0.8f) { SetStage(EPhoneStage::Dimming); }
		break;
	case EPhoneStage::Dimming:
		// a real screen steps down: dim first, then off
		if (OnScreenLight) { OnScreenLight(StageTime < 4.f ? 1.f - 0.65f * FMath::Min(StageTime / 1.5f, 1.f) : 0.35f * (1.f - (StageTime - 4.f) / 0.4f)); }
		if (StageTime > 4.4f) { SetStage(EPhoneStage::Glass); }
		break;
	case EPhoneStage::Glass:
		if (StageTime > 7.f) { SetStage(EPhoneStage::Title); }
		break;
	default:
		break;
	}
	Invalidate(EInvalidateWidgetReason::Paint);
	return EActiveTimerReturnType::Continue;
}

void SPhone::AdvanceTyping()
{
	if (SlipChar != 0)
	{
		if (Time >= SlipDeleteAt) { SlipChar = 0; }
		return;
	}
	if (Time < NextKeyAt) { return; }

	if (SlipAt.Num() > 0 && SlipAt[0] == Typed)
	{
		SlipAt.RemoveAt(0);
		SlipChar = Neighbour(Message[Typed]);
		FlashChar = SlipChar;
		FlashAge = 0.f;
		SlipDeleteAt = Time + SlipHold;
		NextKeyAt = SlipDeleteAt + Timing.TypeInterval;
		return;
	}

	TypeNext();
	const float Progress = float(Typed) / Message.Len();
	float Interval = Timing.TypeInterval * FMath::Lerp(1.f, Timing.TypeSlowdown, Progress) * Jitter.FRandRange(0.6f, 1.4f);
	if (Message[Typed - 1] == TEXT('…')) { Interval += Timing.EllipsisPause; }
	NextKeyAt = Time + Interval;
}

void SPhone::TypeNext()
{
	FlashChar = FChar::ToLower(Message[Typed]);
	FlashAge = 0.f;
	++Typed;
	if (OnProgress) { OnProgress(float(Typed) / Message.Len()); }
	if (Typed == Message.Len()) { SetStage(EPhoneStage::Suggest); }
}

void SPhone::Tap(int32 Index)
{
	++Taps;
	if (Index >= 2)
	{
		Marks.Add({SendCenter, 0.f});
		SetStage(EPhoneStage::Sent);
		return;
	}
	// beside "call", then beside "be": never on a word
	const FVector2f Land = Index == 0 ? FVector2f(SlotCenterX[1] + 50.f, BarTop + BarH / 2 + 14.f)
	                                  : FVector2f(SlotCenterX[0] - 48.f, BarTop + BarH / 2 + 10.f);
	Marks.Add({Land, 0.f});
}

void SPhone::SetStage(EPhoneStage NewStage)
{
	Stage = NewStage;
	StageTime = 0.f;
	if (NewStage == EPhoneStage::Slump && OnSlump) { OnSlump(); }
	if (NewStage == EPhoneStage::Dimming && OnFloor) { OnFloor(); }
	if (NewStage == EPhoneStage::Glass)
	{
		if (OnScreenLight) { OnScreenLight(0.f); }
		if (OnGlass) { OnGlass(); }
	}
}

FReply SPhone::OnKeyDown(const FGeometry&, const FKeyEvent& InKeyEvent)
{
	// she is not listening to the player any more than to her own hand
	return InKeyEvent.GetKey() == EKeys::Escape ? FReply::Unhandled() : FReply::Handled();
}

FReply SPhone::OnMouseButtonDown(const FGeometry&, const FPointerEvent&)
{
	return FReply::Handled().SetUserFocus(SharedThis(this));
}

FGeometry SPhone::PhoneGeometry(const FGeometry& Allotted) const
{
	const FVector2f Size = Allotted.GetLocalSize();
	const float Scale = FMath::Min(Size.Y * 0.86f / PhoneH, Size.X * 0.9f / PhoneW);
	const float W = PhoneW * Scale, H = PhoneH * Scale;
	FVector2f Offset;
	if (Stage >= EPhoneStage::Dimming)
	{
		// lying on the floor, seen from above
		Offset = (Size - FVector2f(W, H)) / 2;
	}
	else
	{
		// right third of a landscape screen; shrinks to fit narrow windows
		Offset = FVector2f(FMath::Min(Size.X * 0.72f - W / 2, Size.X - W - Size.X * 0.04f), (Size.Y - H) * 0.65f);
		if (Stage == EPhoneStage::Slump)
		{
			const float T = FMath::Min(StageTime / DropTime, 1.f);
			Offset.Y += T * T * (Size.Y - Offset.Y + 10.f);  // she lets go; it falls out of frame
		}
	}
	return Allotted.MakeChild(FVector2f(PhoneW, PhoneH), FSlateLayoutTransform(Scale, Offset));
}

TArray<FString> SPhone::Wrap(const FString& Text, const FSlateFontInfo& InFont, float MaxWidth) const
{
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	TArray<FString> Words, Lines;
	Text.ParseIntoArray(Words, TEXT(" "));
	FString Line;
	for (const FString& Word : Words)
	{
		const FString Candidate = Line.IsEmpty() ? Word : Line + TEXT(" ") + Word;
		if (!Line.IsEmpty() && Measure->Measure(Candidate, InFont).X > MaxWidth)
		{
			Lines.Add(Line);
			Line = Word;
		}
		else
		{
			Line = Candidate;
		}
	}
	if (!Line.IsEmpty() || Lines.IsEmpty()) { Lines.Add(Line); }
	// keep a typed trailing space visible on the caret line
	if (Text.EndsWith(TEXT(" "))) { Lines.Last() += TEXT(" "); }
	return Lines;
}

int32 SPhone::OnPaint(const FPaintArgs&, const FGeometry& AllottedGeometry, const FSlateRect&,
	FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle&, bool) const
{
	int32 Layer = LayerId;
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const bool bDropped = Stage == EPhoneStage::Slump && StageTime > DropTime;

	if (!bDropped)
	{
	const FGeometry Phone = PhoneGeometry(AllottedGeometry);

	auto Box = [&](float X, float Y, float W, float H, const FSlateBrush* Brush, const FLinearColor& Color)
	{
		FSlateDrawElement::MakeBox(Out, Layer, Phone.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), Brush, ESlateDrawEffect::None, Color);
	};
	auto Text = [&](float X, float Y, const FString& S, const FSlateFontInfo& F, const FLinearColor& Color)
	{
		FSlateDrawElement::MakeText(Out, Layer, Phone.ToPaintGeometry(FVector2f(1000.f, 100.f), FSlateLayoutTransform(FVector2f(X, Y))), S, F, ESlateDrawEffect::None, Color);
	};
	auto Centered = [&](float CX, float Y, const FString& S, const FSlateFontInfo& F, const FLinearColor& Color)
	{
		Text(CX - Measure->Measure(S, F).X / 2, Y, S, F, Color);
	};

	const FSlateFontInfo Body = Font("Regular", 15), Small = Font("Regular", 10), Bold = Font("Bold", 12);

	// handset and screen
	Box(0, 0, PhoneW, PhoneH, &BodyBrush, FLinearColor::FromSRGBColor(FColor(12, 12, 14)));
	Box(10, 10, PhoneW - 20, PhoneH - 20, &ScreenBrush, FLinearColor::White);
	++Layer;

	// status bar: it is 21:52
	Text(36, 18, TEXT("21:52"), Bold, Ink);
	for (int32 i = 0; i < 4; ++i) { Box(258 + i * 6, 30 - i * 3, 4, 5 + i * 3, &FlatBrush, Ink); }
	Box(290, 22, 26, 12, &KeyBrush, Ink);
	Box(292, 24, 22, 8, &KeyBrush, FLinearColor::White);
	Box(293, 25, 12, 6, &FlatBrush, Ink);
	Box(317, 26, 2, 4, &FlatBrush, Ink);

	// header: Rhea (work)
	Text(22, 46, TEXT("‹"), Font("Regular", 26), Blue);
	Box(158, 50, 44, 44, &PillBrush, FLinearColor::FromSRGBColor(FColor(176, 181, 192)));
	++Layer;
	Centered(180, 58, TEXT("R"), Font("Bold", 17), FLinearColor::White);
	Centered(180, 100, TEXT("Rhea (work) ›"), Font("Regular", 10), Ink);
	Box(10, 124, PhoneW - 20, 1, &FlatBrush, FLinearColor::FromSRGBColor(FColor(216, 216, 220)));

	// compose field, or the sent bubble
	const bool bSent = Stage >= EPhoneStage::Sent;
	FString Draft = bSent ? FString() : Message.Left(Typed);
	if (SlipChar != 0 && !bSent) { Draft.AppendChar(SlipChar); }
	const TArray<FString> DraftLines = Wrap(Draft, Body, ComposeR - ComposeL - 28);
	const float ComposeH = FMath::Max(36.f, DraftLines.Num() * 20.f + 16.f);
	const float ComposeTop = ComposeBottom - ComposeH;
	Box(ComposeL, ComposeTop, ComposeR - ComposeL, ComposeH, &BubbleBrush, FLinearColor::FromSRGBColor(FColor(200, 200, 204)));
	++Layer;
	Box(ComposeL + 1, ComposeTop + 1, ComposeR - ComposeL - 2, ComposeH - 2, &BubbleBrush, FLinearColor::White);
	++Layer;
	if (Draft.IsEmpty())
	{
		Text(ComposeL + 14, ComposeTop + 8, TEXT("Text Message"), Body, Grey);
	}
	for (int32 i = 0; i < DraftLines.Num(); ++i)
	{
		Text(ComposeL + 14, ComposeTop + 8 + i * 20, DraftLines[i], Body, Ink);
	}
	if (!bSent && FMath::Fmod(Time, 1.f) < 0.55f)
	{
		const float CaretX = ComposeL + 14 + Measure->Measure(DraftLines.Last(), Body).X + 1;
		Box(CaretX, ComposeTop + 9 + (DraftLines.Num() - 1) * 20, 2, 19, &FlatBrush, Blue);
	}
	Box(SendCenter.X - 16, SendCenter.Y - 16, 32, 32, &PillBrush, Draft.IsEmpty() ? FLinearColor::FromSRGBColor(FColor(200, 200, 204)) : Blue);
	++Layer;
	Centered(SendCenter.X, SendCenter.Y - 11, TEXT("↑"), Font("Bold", 14), FLinearColor::White);

	if (bSent)
	{
		const TArray<FString> Lines = Wrap(Message, Body, 216);
		float W = 0;
		for (const FString& L : Lines) { W = FMath::Max(W, Measure->Measure(L, Body).X); }
		const float H = Lines.Num() * 20.f + 16.f;
		const float Rise = Stage == EPhoneStage::Sent ? 12.f * (1.f - FMath::Min(StageTime / 0.2f, 1.f)) : 0.f;
		const float Top = ComposeTop - 40 - H + Rise;
		const float Left = PhoneW - 24 - W - 24;
		Box(Left, Top, W + 24, H, &BubbleBrush, Blue);
		++Layer;
		for (int32 i = 0; i < Lines.Num(); ++i) { Text(Left + 12, Top + 8 + i * 20, Lines[i], Body, FLinearColor::White); }
		Centered(180, Top - 22, TEXT("Today 21:52"), Small, Grey);
		if (Stage > EPhoneStage::Sent || StageTime > 0.8f)
		{
			const FString SentLabel = TEXT("Sent 21:52");
			Text(PhoneW - 24 - Measure->Measure(SentLabel, Small).X, Top + H + 4, SentLabel, Small, Grey);
		}
	}

	// keyboard and predictive bar
	Box(10, BarTop, PhoneW - 20, PhoneH - 10 - BarTop, &KeyboardBrush, KeyboardBg);
	++Layer;
	if (Stage >= EPhoneStage::Suggest)
	{
		for (int32 i = 0; i < 3; ++i) { Centered(SlotCenterX[i], BarTop + 10, Suggestions[i], Font("Regular", 14), Ink); }
	}
	else if (Typed < Message.Len())
	{
		// the next word, as the phone guesses it
		int32 Start = Typed;
		while (Start > 0 && Message[Start - 1] != ' ') { --Start; }
		int32 End = Message.Find(TEXT(" "), ESearchCase::CaseSensitive, ESearchDir::FromStart, Typed);
		if (End == INDEX_NONE) { End = Message.Len(); }
		Centered(SlotCenterX[1], BarTop + 10, Message.Mid(Start, End - Start), Font("Regular", 14), Grey);
	}
	Box(123, BarTop + 10, 1, 20, &FlatBrush, SpecialKey);
	Box(237, BarTop + 10, 1, 20, &FlatBrush, SpecialKey);

	const float KeyW = (PhoneW - 20 - 11 * 4) / 10.f;
	auto KeyColor = [&](TCHAR C) { return C == FlashChar && FlashAge < 0.15f ? SpecialKey : FLinearColor::White; };
	for (int32 Row = 0; Row < 3; ++Row)
	{
		const FString Keys = KeyRows[Row];
		const float RowW = Keys.Len() * KeyW + (Keys.Len() - 1) * 4;
		const float X0 = 10 + (PhoneW - 20 - RowW) / 2;
		const float Y = KeysTop + Row * (KeyH + KeyGap);
		for (int32 i = 0; i < Keys.Len(); ++i)
		{
			Box(X0 + i * (KeyW + 4), Y, KeyW, KeyH, &KeyBrush, KeyColor(Keys[i]));
		}
	}
	const float SpecialY = KeysTop + 2 * (KeyH + KeyGap);
	Box(14, SpecialY, 40, KeyH, &KeyBrush, SpecialKey);
	Box(PhoneW - 54, SpecialY, 40, KeyH, &KeyBrush, SpecialKey);
	const float BottomY = KeysTop + 3 * (KeyH + KeyGap);
	Box(14, BottomY, 40, KeyH, &KeyBrush, SpecialKey);
	Box(60, BottomY, PhoneW - 60 - 84, KeyH, &KeyBrush, KeyColor(' '));
	Box(PhoneW - 80, BottomY, 66, KeyH, &KeyBrush, SpecialKey);
	++Layer;
	for (int32 Row = 0; Row < 3; ++Row)
	{
		const FString Keys = KeyRows[Row];
		const float RowW = Keys.Len() * KeyW + (Keys.Len() - 1) * 4;
		const float X0 = 10 + (PhoneW - 20 - RowW) / 2;
		for (int32 i = 0; i < Keys.Len(); ++i)
		{
			Centered(X0 + i * (KeyW + 4) + KeyW / 2, KeysTop + Row * (KeyH + KeyGap) + 9, Keys.Mid(i, 1), Font("Regular", 14), Ink);
		}
	}
	Centered(34, BottomY + 11, TEXT("123"), Font("Regular", 11), Ink);
	Centered(180, BottomY + 11, TEXT("space"), Font("Regular", 11), Ink);
	Centered(PhoneW - 47, BottomY + 11, TEXT("return"), Font("Regular", 11), Ink);
	Box(130, PhoneH - 22, 100, 4, &PillBrush, Ink);

	// where her thumb actually landed
	++Layer;
	for (const FTapMark& M : Marks)
	{
		const float T = M.Age / 0.6f;
		const float R = FMath::Lerp(14.f, 24.f, T);
		Box(M.Pos.X - R, M.Pos.Y - R, 2 * R, 2 * R, &PillBrush, FLinearColor(0.2f, 0.2f, 0.25f, 0.35f * (1.f - T)));
	}

	// the screen dims, then goes to black glass
	++Layer;
	float Dark = 0.f;
	if (Stage == EPhoneStage::Dimming) { Dark = StageTime < 4.f ? 0.65f * FMath::Min(StageTime / 1.5f, 1.f) : FMath::Lerp(0.65f, 1.f, FMath::Min((StageTime - 4.f) / 0.4f, 1.f)); }
	if (Stage >= EPhoneStage::Glass) { Dark = 1.f; }
	if (Dark > 0.f)
	{
		// the whole handset, not just the screen shape: same-shape layers leave bright fringes at the corners
		Box(0, 0, PhoneW, PhoneH, &BodyBrush, FLinearColor(0.004f, 0.004f, 0.006f, Dark));
	}
	if (Stage >= EPhoneStage::Glass && bHasGlass)
	{
		// her face, the bath, and nobody else: a reflection, so mirrored, and clipped to the screen's corners
		++Layer;
		const float A = FMath::Min(StageTime / 0.3f, 1.f);
		const float G = Timing.GlassBrightness;
		FSlateDrawElement::MakeBox(Out, Layer,
			Phone.ToPaintGeometry(FVector2f(PhoneW - 32, PhoneH - 32), FSlateLayoutTransform(FVector2f(16, 16)),
				FSlateRenderTransform(FScale2f(-1.f, 1.f)), FVector2f(0.5f, 0.5f)),
			&GlassBrush, ESlateDrawEffect::None, FLinearColor(G, G * 1.06f, G * 1.25f, A));
	}
	}

	// title card
	if (Stage == EPhoneStage::Title)
	{
		++Layer;
		FSlateDrawElement::MakeBox(Out, Layer, AllottedGeometry.ToPaintGeometry(), &FlatBrush, ESlateDrawEffect::None, FLinearColor(0, 0, 0, FMath::Min(StageTime / 2.5f, 1.f)));
		++Layer;
		LSW::Card(Out, Layer, AllottedGeometry, FText::FromString(TEXT("The seventh month.")), FMath::Clamp((StageTime - 3.f) / 2.f, 0.f, 1.f));  // the chapter cards' face (ChapterUI.h)
	}
	return Layer;
}
