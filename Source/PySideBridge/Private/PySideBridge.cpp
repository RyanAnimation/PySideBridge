#include "PySideBridge.h"
#include "PySideLib.h" 
#include "Widgets/Docking/SDockTab.h"
#include "Framework/Docking/TabManager.h"
#include "Widgets/Layout/SBox.h"
#include "Framework/Application/SlateApplication.h"

const FName FPySideBridgeModule::PySideTabName("PySideWindowBox");

void FPySideBridgeModule::StartupModule()
{
	FGlobalTabmanager::Get()->RegisterNomadTabSpawner(
		PySideTabName,
		FOnSpawnTab::CreateRaw(this, &FPySideBridgeModule::OnSpawnPluginTab))
		.SetDisplayName(FText::FromString("PySide Box Container"))
		.SetMenuType(ETabSpawnerMenuType::Enabled)
		.SetIcon(FSlateIcon(FAppStyle::GetAppStyleSetName(), "LevelEditor.Tabs.Viewports"));
}

void FPySideBridgeModule::ShutdownModule()
{
	if (FSlateApplication::IsInitialized())
	{
		FGlobalTabmanager::Get()->UnregisterNomadTabSpawner(PySideTabName);
	}
	UPySideLib::CachedTab.Reset();
}

TSharedRef<SDockTab> FPySideBridgeModule::OnSpawnPluginTab(const FSpawnTabArgs& SpawnTabArgs)
{
	TSharedRef<SDockTab> NewTab = SNew(SDockTab)
		.TabRole(ETabRole::NomadTab)
		.Label(FText::FromString("PySide Window"))
		[
			SNew(SBox)
				.HAlign(HAlign_Fill)
				.VAlign(VAlign_Fill)
				[
					SNew(SBox)
						.MinDesiredWidth(400.0f)
						.MinDesiredHeight(300.0f)
				]
		];

	UPySideLib::CachedTab = NewTab;

	NewTab->SetOnTabClosed(SDockTab::FOnTabClosedCallback::CreateLambda(
		[](TSharedRef<SDockTab> ClosedTab)
		{
			UPySideLib::CachedTab.Reset();
		}
	));

	return NewTab;
}

IMPLEMENT_MODULE(FPySideBridgeModule, PySideBridge)