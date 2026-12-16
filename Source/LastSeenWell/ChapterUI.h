#pragma once

#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/Paths.h"
#include "Options.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SLeafWidget.h"

/** Shared drawing for the chapters' full-screen Slate layers (cards, lines, the Tracker). */
namespace LSW
{
	/**
	 * The game's two voices (docs/third-party-assets.md): Kineks Text for people (title, cards, lines, choices, menus) and
	 * Mesagni Mono for the machine (AEGIS, the batch, the Night Desk). Loaded from Content/Fonts; a missing file leaves
	 * that face to the engine font, never an error.
	 */
	inline TSharedRef<const FCompositeFont> Family(bool bMono)
	{
		static TSharedPtr<const FCompositeFont> Loaded[2];
		TSharedPtr<const FCompositeFont>& F = Loaded[bMono ? 1 : 0];
		if (!F)
		{
			static const TCHAR* const TypeFaces[][2] = {
				{TEXT("Regular"), TEXT("KineksText-Regular.ttf")}, {TEXT("Oblique"), TEXT("KineksText-Oblique.ttf")},
				{TEXT("Light"), TEXT("KineksText-Light.ttf")}, {TEXT("LightOblique"), TEXT("KineksText-LightOblique.ttf")},
				{TEXT("Medium"), TEXT("KineksText-Medium.ttf")}, {TEXT("SemiBold"), TEXT("KineksText-SemiBold.ttf")}};
			static const TCHAR* const MonoFaces[][2] = {
				{TEXT("Regular"), TEXT("MesagniMono-Regular.otf")}, {TEXT("Italic"), TEXT("MesagniMono-RegularItalic.otf")},
				{TEXT("Light"), TEXT("MesagniMono-Light.otf")}, {TEXT("Bold"), TEXT("MesagniMono-Medium.otf")}};
			TSharedRef<FCompositeFont> C = MakeShared<FCompositeFont>();
			auto Add = [&C](const TCHAR* Face, const TCHAR* File)
			{
				const FString Path = FPaths::ProjectContentDir() / TEXT("Fonts") / File;
				if (FPaths::FileExists(Path)) { C->DefaultTypeface.AppendFont(Face, Path, EFontHinting::Default, EFontLoadingPolicy::LazyLoad); }
			};
			if (bMono) { for (const auto& E : MonoFaces) { Add(E[0], E[1]); } }
			else { for (const auto& E : TypeFaces) { Add(E[0], E[1]); } }
			F = C->DefaultTypeface.Fonts.Num() > 0 ? TSharedPtr<const FCompositeFont>(C) : TSharedPtr<const FCompositeFont>(FCoreStyle::GetDefaultFont());
		}
		return F.ToSharedRef();
	}

	/** The people's voice: Regular, Oblique, Light, LightOblique, Medium, SemiBold. */
	inline FSlateFontInfo Type(float Size, FName Face = TEXT("Regular"), int32 Tracking = 0)
	{
		FSlateFontInfo F(Family(false), Size, Face);
		F.LetterSpacing = Tracking;
		return F;
	}
	/** The machine's voice: Regular, Italic, Light, Bold. */
	inline FSlateFontInfo Mono(float Size, FName Face = TEXT("Regular"), int32 Tracking = 0)
	{
		FSlateFontInfo F(Family(true), Size, Face);
		F.LetterSpacing = Tracking;
		return F;
	}
	/** Labels, menus and cards: small capitals, widely spaced, no closing full stop. */
	inline FText Caps(const FText& T)
	{
		FString S = T.ToString().ToUpper();
		S.RemoveFromEnd(TEXT("."));
		return FText::FromString(S);
	}
	inline FSlateFontInfo LabelFont(float S) { return Type(14 * S, TEXT("Medium"), 280); }
	/** The engine's sans: kept for the phone, whose screen is its own operating system. */
	inline FSlateFontInfo Sans(float Size, const char* Style = "Regular") { return FCoreStyle::GetDefaultFontStyle(Style, int32(Size)); }

	/** Light grey on black glass (dialogue-and-choices.md: 0.85), the focused line at full; speakers dimmer. */
	inline const FLinearColor Paper(0.89f, 0.88f, 0.85f), Faint(0.7f, 0.7f, 0.68f);

	inline FVector2D Measure(const FText& T, const FSlateFontInfo& Font)
	{
		return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, Font);
	}

	inline void Text(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FVector2D& At, const FText& T,
		const FSlateFontInfo& Font, const FLinearColor& C)
	{
		FSlateDrawElement::MakeText(Out, Layer, Geo.ToPaintGeometry(FVector2f(Measure(T, Font)), FSlateLayoutTransform(FVector2f(At))), T, Font,
			ESlateDrawEffect::None, C);
	}

	/**
	 * Text over the scene: a soft dark halo and a drop shadow (Layer), the words on Layer + 1, so pale walls and white
	 * bodies never swallow them. Words sit on the picture like light on black glass.
	 */
	inline void Lit(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FVector2D& At, const FText& T,
		const FSlateFontInfo& Font, const FLinearColor& C)
	{
		const float K = FMath::Max(1.f, Font.Size / 16.f);
		FSlateFontInfo Halo = Font;
		Halo.OutlineSettings = FFontOutlineSettings(FMath::Max(1, FMath::RoundToInt(K * 1.2f)), FLinearColor(0, 0, 0, 0.45f * C.A));  // outlines ignore the tint
		const FVector2D Shift(Halo.OutlineSettings.OutlineSize, 0);  // the batcher moves outlined words right by the outline
		Text(Out, Layer, Geo, At + FVector2D(0, K), T, Font, FLinearColor(0, 0, 0, 0.55f * C.A));
		Text(Out, Layer + 1, Geo, At - Shift, T, Halo, C);
	}

	/** Splits text into rows no wider than MaxWidth (by words). */
	inline TArray<FText> Wrap(const FText& T, const FSlateFontInfo& Font, float MaxWidth)
	{
		TArray<FString> Words;
		T.ToString().ParseIntoArray(Words, TEXT(" "));
		TArray<FText> Rows;
		FString Row;
		for (const FString& W : Words)
		{
			const FString Try = Row.IsEmpty() ? W : Row + TEXT(" ") + W;
			if (!Row.IsEmpty() && Measure(FText::FromString(Try), Font).X > MaxWidth) { Rows.Add(FText::FromString(Row)); Row = W; }
			else { Row = Try; }
		}
		if (!Row.IsEmpty()) { Rows.Add(FText::FromString(Row)); }
		return Rows;
	}

	inline void Box(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FVector2D& At, const FVector2D& Size,
		const FSlateBrush* Brush, const FLinearColor& C)
	{
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(At))), Brush, ESlateDrawEffect::None, C);
	}

	/** An outline only (MakeBox fills a rounded brush with the tint, so outlines are drawn as lines). */
	inline void Frame(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FVector2D& At, const FVector2D& Size,
		const FLinearColor& C, float Thickness)
	{
		const TArray<FVector2f> P{FVector2f(At), FVector2f(At + FVector2D(Size.X, 0)), FVector2f(At + Size), FVector2f(At + FVector2D(0, Size.Y)), FVector2f(At)};
		FSlateDrawElement::MakeLines(Out, Layer, Geo.ToPaintGeometry(), P, ESlateDrawEffect::None, C, true, Thickness);
	}

	/** A short horizontal rule: the mark beside a focused option (dialogue-and-choices.md), and its hold filling. */
	inline void Rule(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FVector2D& At, float Width, float Thickness, const FLinearColor& C)
	{
		const TArray<FVector2f> P{FVector2f(At), FVector2f(At + FVector2D(Width, 0))};
		FSlateDrawElement::MakeLines(Out, Layer, Geo.ToPaintGeometry(), P, ESlateDrawEffect::None, C, true, Thickness);
	}

	/**
	 * Words over the white rooms need a little dark under them: a soft gradient from Top to the bottom edge, never a box.
	 * It starts clear and is barely there at its deepest, so the picture stays the picture.
	 */
	inline void Shade(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, float Top, float Alpha)
	{
		if (Alpha <= 0.f) { return; }
		const FVector2D G = Geo.GetLocalSize();
		const float H = G.Y - Top;
		const TArray<FSlateGradientStop> Stops{FSlateGradientStop(FVector2f(0, 0), FLinearColor(0, 0, 0, 0)),
			FSlateGradientStop(FVector2f(0, H * 0.45f), FLinearColor(0, 0, 0, 0.55f * Alpha)), FSlateGradientStop(FVector2f(0, H), FLinearColor(0, 0, 0, 0.72f * Alpha))};
		FSlateDrawElement::MakeGradient(Out, Layer, Geo.ToPaintGeometry(FVector2f(G.X, H), FSlateLayoutTransform(FVector2f(0, Top))), Stops, Orient_Horizontal);
	}

	/** A chapter card: centred small capitals, widely spaced, on the curtain. */
	inline void Card(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, const FText& T, float Alpha)
	{
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FText C = Caps(T);
		const FSlateFontInfo F = Type(24 * S, TEXT("Light"), 480);
		Text(Out, Layer, Geo, (Geo.GetLocalSize() - Measure(C, F)) / 2, C, F, FLinearColor(Paper.R, Paper.G, Paper.B, 0.86f * Alpha));
	}
}

/** The curtain, the card and the spoken line (text until Voice exists). */
class SCaption : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SCaption) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) { SetVisibility(EVisibility::HitTestInvisible); }

	float Curtain = 1.f;  // 1 = black
	FText Card;
	float CardAlpha = 0.f;
	FText Speaker, Line;
	float LineAlpha = 0.f;
	float Scrim = 0.f;  // the shade under the lines, held by a director through a run of lines so it never flickers

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer,
		const FWidgetStyle&, bool) const override
	{
		using namespace LSW;
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D G = Geo.GetLocalSize();
		LSW::Shade(Out, Layer, Geo, G.Y - 330 * S * LSWOptions::SubtitleScale(), FMath::Max(Scrim, Line.IsEmpty() ? 0.f : LineAlpha) * (1.f - Curtain));
		if (Curtain > 0.f) { FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(), &Flat, ESlateDrawEffect::None, FLinearColor(0, 0, 0, Curtain)); }
		if (CardAlpha > 0.f && !Card.IsEmpty()) { LSW::Card(Out, Layer + 1, Geo, Card, CardAlpha); }
		if (LineAlpha > 0.f && !Line.IsEmpty())
		{
			// subtitles: centred low over the shade, sized by the player's option; the speaker above in spaced capitals, large enough to read at a glance
			const float K = LSWOptions::SubtitleScale();
			const FSlateFontInfo F = Type(26 * S * K), N = Type(16 * S * K, TEXT("SemiBold"), 220);
			const TArray<FText> Rows = Wrap(Line, F, G.X * 0.5f);
			const float RowH = F.Size * 1.36f * (96.f / 72.f);
			const float Bottom = G.Y - 84 * S, TopRow = Bottom - Rows.Num() * RowH;
			if (!Speaker.IsEmpty())
			{
				const FText Name = Caps(Speaker);
				Lit(Out, Layer + 1, Geo, FVector2D((G.X - Measure(Name, N).X) / 2, TopRow - N.Size * 2.1f), Name, N, FLinearColor(0.93f, 0.82f, 0.66f, 0.92f * LineAlpha));
			}
			for (int32 I = 0; I < Rows.Num(); ++I)
			{
				Lit(Out, Layer + 1, Geo, FVector2D((G.X - Measure(Rows[I], F).X) / 2, TopRow + I * RowH), Rows[I], F, FLinearColor(Paper.R, Paper.G, Paper.B, 0.94f * LineAlpha));
			}
		}
		return Layer + 4;
	}

private:
	FSlateColorBrush Flat{FLinearColor::White};
};

/**
 * The minimal Symbiosis Tracker (design/gdd/symbiosis-tracker.md): one room per character, objects
 * inside, a thread for a crossing. World first: before the receiving chapter is played the object is
 * only an outline; after it, its state. Never a bar or a number.
 */
class STracker : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(STracker) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&) {}

	enum class EMug : uint8 { Outline, Two, One };
	EMug Mug = EMug::Outline;
	FText Button;              // "Play" or "Close"
	TFunction<void()> OnContinue;
	float Alpha = 0.f;

	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent& E) override
	{
		const FKey K = E.GetKey();
		if (K == EKeys::Escape) { return FReply::Unhandled(); }
		if (!E.IsRepeat() && (K == EKeys::E || K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom)) { Continue(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { Continue(); return FReply::Handled(); }
	void Continue() { if (Alpha > 0.9f && OnContinue) { OnContinue(); } }

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer,
		const FWidgetStyle&, bool) const override
	{
		using namespace LSW;
		const float S = Geo.GetLocalSize().Y / 1080.f;
		const FVector2D G = Geo.GetLocalSize();
		const FLinearColor Glass(0.02f, 0.022f, 0.026f, Alpha), Line(0.55f, 0.6f, 0.62f, 0.7f * Alpha), Ink(0.86f, 0.88f, 0.86f, Alpha);
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(), &Flat, ESlateDrawEffect::None, Glass);

		// three rooms, left to right in the order they were lived
		const FVector2D Room(440 * S, 300 * S);
		const float Y = G.Y * 0.36f, Gap = (G.X - 3 * Room.X) / 4;
		const TCHAR* Names[3] = {TEXT("Julian · the Night Desk"), TEXT("Vance · 08:14"), TEXT("Rhea · the kitchen, 07:40")};
		FVector2D At[3];
		for (int32 I = 0; I < 3; ++I)
		{
			At[I] = FVector2D(Gap + I * (Room.X + Gap), Y);
			Frame(Out, Layer + 1, Geo, At[I], Room, Line, 1.f * S);
			Text(Out, Layer + 1, Geo, At[I] + FVector2D(0, -34 * S), Caps(FText::FromString(Names[I])), LabelFont(S), FLinearColor(Ink.R, Ink.G, Ink.B, 0.6f * Alpha));
		}
		// the objects: two stamps at the booth, the console at 08:14
		Frame(Out, Layer + 2, Geo, At[0] + FVector2D(150, 190) * S, FVector2D(50, 34) * S, Ink, 1.5f * S);
		Frame(Out, Layer + 2, Geo, At[0] + FVector2D(240, 190) * S, FVector2D(50, 34) * S, Ink, 1.5f * S);
		Frame(Out, Layer + 2, Geo, At[1] + FVector2D(140, 120) * S, FVector2D(160, 100) * S, Ink, 1.5f * S);

		// the thread: Vance's console to Rhea's counter
		const FVector2D From = At[1] + FVector2D(300, 170) * S, To = At[2] + FVector2D(150, 200) * S;
		TArray<FVector2f> Points{FVector2f(From), FVector2f((From + To) / 2 + FVector2D(0, -60 * S)), FVector2f(To)};
		FSlateDrawElement::MakeLines(Out, Layer + 2, Geo.ToPaintGeometry(), Points, ESlateDrawEffect::None, Line, true, 1.5f * S);

		// the mug (or mugs) on Rhea's counter
		const FVector2D Mug1 = At[2] + FVector2D(170, 180) * S, Mug2 = At[2] + FVector2D(250, 180) * S, MugSize = FVector2D(44, 56) * S;
		auto DrawMug = [&](const FVector2D& At)
		{
			if (Mug == EMug::Outline) { Frame(Out, Layer + 2, Geo, At, MugSize, Line, 1.5f * S); }  // world first: not yet played
			else { Box(Out, Layer + 2, Geo, At, MugSize, &Filled, Ink); }
		};
		DrawMug(Mug1);
		if (Mug == EMug::Two || Mug == EMug::Outline) { DrawMug(Mug2); }
		const TCHAR* Label = Mug == EMug::One ? TEXT("Second mug: one mug") : Mug == EMug::Two ? TEXT("Second mug: poured away") : TEXT("Second mug");
		Text(Out, Layer + 2, Geo, At[2] + FVector2D(150, 250) * S, FText::FromString(Label), Type(15 * S), FLinearColor(Ink.R, Ink.G, Ink.B, 0.75f * Alpha));

		// the one control
		const FSlateFontInfo B = LabelFont(S);
		const FText BT = Caps(Button);
		const FVector2D BS = Measure(BT, B);
		Rule(Out, Layer + 2, Geo, FVector2D((G.X - BS.X) / 2 - 30 * S, G.Y * 0.78f + BS.Y * 0.5f), 14 * S, 1.f * S, Ink);
		Text(Out, Layer + 3, Geo, FVector2D((G.X - BS.X) / 2, G.Y * 0.78f), BT, B, Ink);
		return Layer + 4;
	}

private:
	FSlateColorBrush Flat{FLinearColor::White};
	FSlateRoundedBoxBrush Filled{FLinearColor::White, 8.f};
};
