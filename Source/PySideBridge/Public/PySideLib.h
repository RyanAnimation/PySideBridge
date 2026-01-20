#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Widgets/Docking/SDockTab.h"
#include "PySideLib.generated.h"

USTRUCT(BlueprintType)
struct FPysideTabState
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly, Category = "PySide")
    bool bExists = false;

    UPROPERTY(BlueprintReadOnly, Category = "PySide")
    bool bIsVisible = false;

    UPROPERTY(BlueprintReadOnly, Category = "PySide")
    FVector2D Position = FVector2D::ZeroVector;

    UPROPERTY(BlueprintReadOnly, Category = "PySide")
    FVector2D Size = FVector2D::ZeroVector;

    // --- 修复编译错误的关键：必须声明这两个变量 ---

    // 调试日志：告诉 Python C++ 到底发现了什么
    UPROPERTY(BlueprintReadOnly, Category = "PySide")
    FString DebugLog = TEXT("");

    // 调试标志：是否在渲染树中找到
    UPROPERTY(BlueprintReadOnly, Category = "PySide")
    bool bIsInDrawer = false;
};

UCLASS()
class PYSIDEBRIDGE_API UPySideLib : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    static TWeakPtr<SDockTab> CachedTab;

    UFUNCTION(BlueprintCallable, Category = "PySide")
    static FPysideTabState GetPySideTabState();
};