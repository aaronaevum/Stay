//
//  SharedStorageManager.h
//  Stay
//
//  Created by ris on 2022/5/31.
//

#import <Foundation/Foundation.h>
#import "UserscriptHeaders.h"
#import "UserscriptInfo.h"
#import "ActivateChanged.h"

NS_ASSUME_NONNULL_BEGIN

static inline NSString * _Nonnull FCSharedDirectory(void){
    NSString *groupPath = [[[NSFileManager defaultManager]
             containerURLForSecurityApplicationGroupIdentifier:
                 @"group.com.aaronaevum.stay"] path];
    if (groupPath.length > 0){
        return groupPath;
    }
    // The App Group container is unavailable when the app is signed with
    // a profile that does not provision the group (e.g. sideloaded
    // builds): the container URL is nil, and passing the resulting nil
    // path to +[NSURL fileURLWithPath:] throws and kills the app at
    // launch. Fall back to a dedicated app-local directory instead.
    NSString *libraryPath = [NSSearchPathForDirectoriesInDomains(NSLibraryDirectory, NSUserDomainMask, YES) firstObject];
    NSString *fallbackPath = [libraryPath stringByAppendingPathComponent:@"StaySharedContainer"];
    [[NSFileManager defaultManager] createDirectoryAtPath:fallbackPath
                              withIntermediateDirectories:YES
                                               attributes:nil
                                                    error:nil];
    return fallbackPath;
}

static inline NSString * _Nonnull FCDataDirectory(void){
    return [FCSharedDirectory() stringByAppendingPathComponent:@".stay/data"];
}

@interface SharedStorageManager : NSObject

+ (instancetype)shared;
@property (nonatomic, strong, nullable) UserscriptHeaders *userscriptHeaders;
@property (nonatomic, strong, nullable) ActivateChanged *activateChanged;
- (UserscriptInfo *)getInfoOfUUID:(NSString *)uuid;
@end

NS_ASSUME_NONNULL_END
