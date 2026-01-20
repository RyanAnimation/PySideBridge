using UnrealBuildTool;

public class PySideBridge : ModuleRules
{
    public PySideBridge(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = ModuleRules.PCHUsageMode.UseExplicitOrSharedPCHs;

        PublicDependencyModuleNames.AddRange(
            new string[]
            {
                "Core",
                "Slate",        // [关键] STabDrawer 位于 Slate 模块
				"SlateCore",    // [关键] UI 核心基础
				"ToolWidgets",  // 之前的 Sidebar 依赖
				// "AppFramework" // 备选：如果 Slate 不行，有时 docking 逻辑在这个模块里
			}
        );

        PrivateDependencyModuleNames.AddRange(
            new string[]
            {
                "CoreUObject",
                "Engine",
                "Projects",
                "PythonScriptPlugin"
            }
        );
    }
}