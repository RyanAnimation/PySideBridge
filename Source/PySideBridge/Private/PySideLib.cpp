#include "PySideLib.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/SWindow.h"
#include "Framework/Docking/TabManager.h"
#include "Widgets/Docking/SDockTab.h"

TWeakPtr<SDockTab> UPySideLib::CachedTab = nullptr;

// --- 核心：搜索任意 Widget 是否在可见渲染树中 ---
static bool IsWidgetInVisibleTree(TSharedRef<SWidget> TargetWidget, FString& OutPath)
{
    TArray<TSharedRef<SWindow>> AllWindows;
    FSlateApplication::Get().GetAllVisibleWindowsOrdered(AllWindows);

    for (const TSharedRef<SWindow>& Window : AllWindows)
    {
        TArray<TSharedRef<SWidget>> Queue;
        Queue.Add(Window);

        FString WindowType = Window->GetTypeAsString();
        int32 Safety = 0;

        // 遍历整个窗口的 UI 树
        while (Queue.Num() > 0 && Safety++ < 10000)
        {
            TSharedRef<SWidget> Current = Queue[0];
            Queue.RemoveAt(0);

            // 【关键比对】：指针地址匹配
            if (Current == TargetWidget)
            {
                OutPath = FString::Printf(TEXT("Found in [%s]"), *WindowType);
                return true;
            }

            FChildren* Children = Current->GetChildren();
            if (Children)
            {
                for (int32 i = 0; i < Children->Num(); i++)
                {
                    Queue.Add(Children->GetChildAt(i));
                }
            }
        }
    }
    return false;
}

FPysideTabState UPySideLib::GetPySideTabState()
{
    FPysideTabState Result;
    FString LogBuilder;

#if WITH_EDITOR
    TSharedPtr<SDockTab> FoundTab = UPySideLib::CachedTab.Pin();

    // 重新查找兜底
    if (!FoundTab.IsValid())
    {
        FoundTab = FGlobalTabmanager::Get()->FindExistingLiveTab(FName("PySideWindowBox"));
        if (FoundTab.IsValid()) UPySideLib::CachedTab = FoundTab;
    }

    if (FoundTab.IsValid())
    {
        Result.bExists = true;

        // 1. 获取【内容控件】(SBox)
        // 我们追踪这个内容，而不是 SDockTab 外壳，以防外壳在侧边栏操作中被置换
        TSharedRef<SWidget> ContentWidget = FoundTab->GetContent();

        // 更新几何信息
        FGeometry Geo = ContentWidget->GetTickSpaceGeometry();
        Result.Position = Geo.GetAbsolutePosition();
        Result.Size = Geo.GetAbsoluteSize();

        // 2. 在渲染树里找这个内容控件
        FString FindPath;
        bool bContentIsRendered = IsWidgetInVisibleTree(ContentWidget, FindPath);

        // 3. 坐标防御
        bool bOnScreen = Result.Position.X > -4000.0f && Result.Position.Y > -4000.0f;

        // 4. 最终判定
        // 只有当内容控件确实在渲染树里，且坐标正常时，才显示
        Result.bIsVisible = bContentIsRendered && bOnScreen && (Result.Size.X > 1.0f);

        // 5. 生成日志
        if (Result.bIsVisible)
        {
            LogBuilder = FString::Printf(TEXT("VISIBLE | %s | Pos: %s"), *FindPath, *Result.Position.ToString());
        }
        else
        {
            LogBuilder = FString::Printf(TEXT("HIDDEN | Content InTree: %s | OnScreen: %s"),
                bContentIsRendered ? TEXT("Yes") : TEXT("No"),
                bOnScreen ? TEXT("Yes") : TEXT("No"));
        }

        Result.DebugLog = LogBuilder;
        Result.bIsInDrawer = bContentIsRendered; // 这里现在不会报错了
    }
    else
    {
        Result.DebugLog = TEXT("Invalid Tab Ptr");
    }
#endif

    return Result;
}