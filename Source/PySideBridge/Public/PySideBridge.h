#pragma once

#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"

class FPySideBridgeModule : public IModuleInterface
{
public:
	/** IModuleInterface implementation */
	virtual void StartupModule() override;
	virtual void ShutdownModule() override;

	/** 创建 Tab 的回调函数 */
	TSharedRef<class SDockTab> OnSpawnPluginTab(const class FSpawnTabArgs& SpawnTabArgs);

	/** Tab 的唯一 ID */
	static const FName PySideTabName;
};