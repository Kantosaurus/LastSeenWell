using UnrealBuildTool;

public class LastSeenWell : ModuleRules
{
	public LastSeenWell(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "NavigationSystem", "CinematicCamera" });
		PrivateIncludePaths.Add(ModuleDirectory);  // Private/Tests include the flat module headers
		PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore", "LevelSequence", "MovieScene", "AudioMixer", "RenderCore", "RHI" });
	}
}
