#pragma once

#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "LSWBodyAnim.h"
#include "StoryChapter.generated.h"

class AEveningCharacter;
class AInteractable;
class SCaption;
class SChoiceScreen;
class SPhoneScreen;
class SPauseMenu;
class SOptionsMenu;
class STitleMenu;

/** Holds when the fact Key equals Value (or does not, with bNegate). Key "band.PTL" reads a band. */
USTRUCT(BlueprintType)
struct FStoryCondition
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Key;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Value;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") bool bNegate = false;
};

/** Sets a fact (Key = Value) and/or moves a hidden metric (Metric += Delta). */
USTRUCT(BlueprintType)
struct FStoryEffect
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Key;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Value;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Metric;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") float Delta = 0.f;
};

USTRUCT(BlueprintType)
struct FStoryLine
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FText Speaker;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FText Text;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") float Pause = 0.6f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<FStoryCondition> Requires;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<TObjectPtr<AActor>> Show;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<TObjectPtr<AActor>> Hide;
};

USTRUCT(BlueprintType)
struct FStoryOption
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FText Label;
	/** Only offered when these hold (Return Night's options depend on the bands). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<FStoryCondition> Requires;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<FStoryEffect> Effects;
	/** Jump to this label after choosing (None: the next beat). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Goto;
	/** A heavy choice: confirmed by a three-second hold (dialogue-and-choices.md). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") bool bHold = false;
	/** Said aloud once chosen (empty: nothing). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FText Reply;
};

UENUM(BlueprintType)
enum class EStoryBeatKind : uint8
{
	Card,      // black, a line of text (Text), back in
	Use,       // explore until Target is used
	Lines,     // spoken lines (Lines), the player watches
	Choice,    // a choice (Text = prompt, Options; Timer > 0 = timed; bAegis = an Aegis prompt)
	Phone,     // a phone screen (Text = contact; Lines = messages; bTyped = the player types the last one)
	Effect,    // apply Effects
	Goto,      // jump to Goto
	Teleport,  // a curtain cut: the player to TeleportTo
	FixBands,  // 20:00, Day 29
	End,       // the chapter ends: NextLevel (None: back to the title)
};

USTRUCT(BlueprintType)
struct FStoryBeat
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") EStoryBeatKind Kind = EStoryBeatKind::Card;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Label;
	/** The beat runs only when all of these hold. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<FStoryCondition> Requires;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FText Text;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TObjectPtr<AInteractable> Target;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<FStoryLine> Lines;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<FStoryOption> Options;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") float Timer = 0.f;
	/** Chosen when the timer runs out (dialogue-and-choices.md: silence is a visible choice). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") int32 SilenceOption = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") bool bAegis = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") bool bTyped = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<FStoryEffect> Effects;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName Goto;
	/** A fixed camera for Lines / Choice / Phone (none: her own camera). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TObjectPtr<AActor> Camera;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TObjectPtr<AActor> TeleportTo;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<TObjectPtr<AActor>> Show;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") TArray<TObjectPtr<AActor>> Hide;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story") FName NextLevel;
};

/**
 * Plays one chapter as data: cards, walks to a thing and its use, spoken lines, choices (timed,
 * held, Aegis prompts), the phone, effects on the run's facts and hidden metrics, jumps, cuts.
 * Built by Scripts/chapter_kit.py from Scripts/chapters/chNN.py. Autosaves at its start.
 */
UCLASS()
class AStoryChapter : public AActor
{
	GENERATED_BODY()

public:
	AStoryChapter();

	UPROPERTY(EditAnywhere, Category = "Story") TObjectPtr<AEveningCharacter> Player;
	UPROPERTY(EditAnywhere, Category = "Story") TArray<FStoryBeat> Beats;
	/** "Chapter 3 · Twelve Nineteen" (shown on the first card's line above). */
	UPROPERTY(EditAnywhere, Category = "Story") FText ChapterTitle;
	/** The chapter's piece of the score, /Game/Audio/<Music> (Scripts/chapter_kit.py MUSIC: one per voice); None for silence. */
	UPROPERTY(EditAnywhere, Category = "Story") FName Music;
	/** The point-of-view character: who speaks a choice's reply (its voice key). */
	UPROPERTY(EditAnywhere, Category = "Story") FName Pov;
	TWeakObjectPtr<class UAudioComponent> Voice;

	virtual void Tick(float DeltaSeconds) override;

	/** True when every condition holds against the run's state. */
	static bool Holds(const UObject* Context, const TArray<FStoryCondition>& Conditions);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	/**
	 * The people (design/gdd/characters.md): every story MetaHuman in the map gets ULSWBodyAnim (idle, head turns, blinks,
	 * lip-sync). A line's speaker is found by its actor tags (the builder's label, e.g. "LeoFront") or its MetaHuman's name.
	 */
	FLSWCast People;
	/** The speaker's face plays the line's bake (Scripts/bake_lipsync.py); everyone near turns toward the speaker. */
	void Animate(const FText& Speaker, const FText& Text);
	/**
	 * A line with no authored camera is framed over the listener's shoulder onto the speaker's face (shot and reverse
	 * shot, shallow focus). The camera is pulled in front of any wall between them; a beat's own camera always wins.
	 */
	void FrameShot(const AActor* Speaker, const AActor* Listener);
	UPROPERTY(Transient) TObjectPtr<class ACineCameraActor> ShotCamera;
	/**
	 * The face light: a soft, shadowless lamp that rides beside whatever camera is live and lights the people only
	 * (lighting channel 1, which every skeletal mesh in the map joins). Rooms keep their own light and mood; faces stop
	 * going black against a window or a dark platform. lsw.FaceLight sets its candelas (0: off).
	 */
	UPROPERTY(Transient) TObjectPtr<class UPointLightComponent> FaceLight;
	void RigFaceLight();
	void Enter(int32 Index);
	void Next() { Enter(Current + 1); }
	void Jump(FName Label);
	void Apply(const TArray<FStoryEffect>& Effects);
	void SetView(AActor* Camera);
	void ShowWidget(TSharedPtr<class SWidget> W, bool bFocus);
	void HideWidget(TSharedPtr<class SWidget> W);
	void OnChosen(int32 Option);
	void OnTargetUsed(AInteractable*);
	void Shot(const FString& Name);
	void AutoPlay(float DeltaSeconds);

	TSharedPtr<SCaption> Caption;
	TSharedPtr<SChoiceScreen> ChoiceScreen;
	TSharedPtr<SPhoneScreen> PhoneScreen;
	int32 Current = -1;
	float BeatTime = 0.f;
	int32 LineIndex = -1;
	float LineClock = 0.f;
	float LineShown = 0.f;
	bool bCurtainDown = true;
	bool bLeaving = false;
	bool bUsed = false;
	FName PendingGoto;
	bool bAutoPlay = false;
	int32 ShotCount = 0;
	TSet<FString> ShotsTaken;
	TArray<FVector> Path;   // self-play: the navmesh path to the Use target
	int32 PathIndex = 0;
	int32 PathFor = -1;
	float PlannedAt = -10.f;
	TWeakObjectPtr<class UAudioComponent> Score;
};

/** The game mode: no default pawn (chapters place theirs), Esc opens the pause menu, and the mix's master gain. */
UCLASS(Config = Game)
class ALSWGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	ALSWGameMode();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/**
	 * Lift of the whole mix in dB (DefaultGame.ini). The sources are delivered quiet (audio.md Rule 15: room tones
	 * -30 LUFS, one-shot peaks -12 dBFS); this brings a chapter to the -23 LUFS game mix. 7.5 dB measured on Ch02.
	 */
	UPROPERTY(Config, EditAnywhere, Category = "Audio")
	float MixGainDb = 0.f;

private:
	/** -LSWPerf on the command line: frame, thread and GPU times and memory go to the log ("LSWPerf ...") every
	 *  5 s and as a summary when the map ends, so self-play runs can be profiled map by map. */
	struct FPerf { int32 Frames = 0; double Ms = 0, Game = 0, Render = 0, Gpu = 0; float Worst = 0; int32 Hitches = 0; };
	void LogPerf(const TCHAR* Kind, const FPerf& P) const;
	void SpawnLook();
	bool bPerf = false;
	float PerfAge = 0.f;
	FPerf Window, Map;
	uint64 PeakUsedMB = 0;
	/** Self-play saves a screenshot at each beat and its GPU readback stalls the next frame ~150 ms; that frame is not counted. */
	bool bShotFrame = false;
	FDelegateHandle ShotHandle;
	/** On the empty map LSWOpenLevel passes through: the chapter to open, and the frames waited so far. */
	FString GapNext;
	int32 GapFrames = 0;
};

UCLASS()
class ALSWPlayerController : public APlayerController
{
	GENERATED_BODY()
public:
	void TogglePause();
protected:
	virtual void SetupInputComponent() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
private:
	TSharedPtr<SPauseMenu> Menu;
	TSharedPtr<SOptionsMenu> Options;
};

/** One playable level on the title's Chapters page. */
USTRUCT(BlueprintType)
struct FTitleChapter
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Title") FName Level;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Title") FText Title;
};

/** The title screen: Continue (when a save exists), New game, Load, Chapters, Options, Credits, Quit. -PrologueAutoPlay starts a new game. */
UCLASS()
class ATitleDirector : public AActor
{
	GENERATED_BODY()
public:
	ATitleDirector();
	UPROPERTY(EditAnywhere, Category = "Title") FName FirstLevel = TEXT("Prologue");
	/** Drawn behind the menu, fading in with it (Scripts/build_title.py imports assets/art/title_backdrop.jpg). */
	UPROPERTY(EditAnywhere, Category = "Title") TObjectPtr<class UTexture2D> Backdrop;
	/** Every level in play order (Scripts/build_title.py fills it); the Chapters page starts any of them. */
	UPROPERTY(EditAnywhere, Category = "Title") TArray<FTitleChapter> Chapters;
	virtual void Tick(float DeltaSeconds) override;
protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
private:
	TSharedPtr<STitleMenu> Menu;
	TSharedPtr<SOptionsMenu> Options;
	TWeakObjectPtr<class UAudioComponent> Score;
	float Clock = 0.f;
	bool bStarted = false;
	bool bRolled = false;  // opened after an ending: the credits roll first
};
