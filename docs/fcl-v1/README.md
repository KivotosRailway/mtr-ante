# MTR-ANTE FCL-v1 · 修改说明与源码补丁

> 非官方兼容性补丁｜基于 ANTE 1.1.0 / Minecraft 1.20.1｜2026-12-02

## 1. 上游与交付范围

- 上游：Aphrodite's Nemo's Transit Expansion（ANTE），作者 Zbx1425、Aphrodite281。
- 仓库：https://github.com/aphrodite281/mtr-ante
- 发行版：https://github.com/aphrodite281/mtr-ante/releases/tag/1.1.0
- 标签：`1.1.0`；提交：`d0e2a09804eefbe42c166b4af7c001011f0e4c8f`。
- 上游 MIT 许可证见 `LICENSE`；发布修改版时保留版权及许可声明，并注明非官方修改。

本包是完整的 **FCL-v1 修改部分**，并非整套上游源码的镜像。上游完整源码需另行获取；当前环境未能下载完整源码归档。原 FCL-v1 实际采用构建后修改 JAR 的方式，没有重新编译 Java，因此不存在被修改的 Java 源文件。

## 2. 文件清单

| 文件 | 用途 |
| --- | --- |
| `resources/fabric-mtrsteamloco.mixins.json` | 从实际 FCL-v1 提取的完整已修改配置 |
| `patches/fcl-v1-jar.patch` | 从两个实际 JAR 生成的统一差异 |
| `tools/patch_jar.py` | 可执行的补丁源码；复现实际 FCL-v1（已验证） |
| `patches/fabric-source.patch` | 可选的 Fabric Gradle 构建期改法；尚未实际编译验证 |
| `LICENSE` | 上游 MIT 许可原文 |

## 3. 问题背景

测试环境：FCL 1.3.4.9、Android 15 ARM64、Fabric Loader 0.19.3、Java 21、LWJGL 3.3.3 或 3.4.1。原始错误：

```text
java.lang.NoSuchMethodError:
'long org.lwjgl.glfw.GLFW.nglfwCreateWindow(int, int, long, long, long)'
at fabric.cn.zbx1425.sowcer.ContextCapability.createWindow(ContextCapability.java:30)
at org.lwjgl.glfw.GLFW.handler$dep000$mtrsteamloco$glfwCreateWindow(...)
```

ANTE 的 `GLFWMixin` 拦截 GLFW 窗口创建，在回调内调用 `ContextCapability.createWindow`，再通过 `setReturnValue` 替换原本结果。FCL 的适配版 GLFW 没有对应 `nglfwCreateWindow` 方法，导致 Java 方法解析失败。升级 FCL 内置 LWJGL 到 3.4.1 后依旧出现该问题。

FCL-v1 取消该 Mixin 的注册，使 Minecraft 回到 FCL 自身的窗口创建流程。它没有增加 GLFW API，也没有改变 Sowcer 或 OpenGL 的具体实现。

## 4. 实际修改

合并版 JAR 根目录：`fabric-mtrsteamloco.mixins.json`。

```diff
     "TrainClientAccessor",
     "TrainClientMixin",
     "TrainClientRegistryMixin",
-    "GLFWMixin",
     "DynamicImageAccessor"
```

仅从 `client` 数组删除 `GLFWMixin`。保留 `GLFWMixin.class`、`ContextCapability.class`、其余 Mixin、Forge 配置、模组 ID `mtrsteamloco` 和版本 `1.1.0+1.20.1`。无新增文件或移除 JAR 内部条目。

注意：上游源文件为 `common/src/main/resources/mtrsteamloco.mixins.json`，并非最终合并 JAR 中带 `fabric-` 前缀的配置。该源文件由 Fabric 和 Forge 共用，直接删除其中的条目会同时改变两端构建结果，不等同于实际 FCL-v1。

## 5. 精确复现（推荐，已验证）

准备原版合并 JAR 与 Python 3。无需 JDK、Root 或改动 FCL。解压本包后在其目录执行：

```powershell
python tools/patch_jar.py "MTR-ANTE-1.1.0+1.20.1.jar" "MTR-ANTE-1.1.0+1.20.1-FCL-v1.jar"
```

输入文件必须为原版，输出文件必须不存在。脚本检查模组 ID、版本、JSON 结构、ZIP 完整性与签名，并验证唯一变更为目标配置。生成文件的 ZIP 压缩元数据可能不同，不要求整包 SHA-256 一致；内部文件内容与实际 v1 已逐项比对一致。

## 6. 从上游源码构建

获取源码：

```powershell
git clone --branch 1.1.0 https://github.com/aphrodite281/mtr-ante.git
git -C mtr-ante rev-parse HEAD
```

确认提交为上文记录的 SHA。进入 `mtr-ante`，按上游说明准备 JDK、Gradle 及依赖。原仓库要求先执行 `setupLibrary`：

```powershell
.\gradlew.bat setupLibrary -PbuildVersion=1.20.1
.\gradlew.bat build -PbuildVersion=1.20.1
```

Linux/macOS 使用 `./gradlew`。上游 Forgix 合并产物预期位于 `build/MTR-ANTE-1.1.0+1.20.1.jar`。构建成功后用第 5 节脚本修改该合并产物即可。这是与实际 FCL-v1 最相符的流程；重新编译的上游 JAR 可能因依赖、构建时间等原因不同。本次未运行 Gradle 全量构建。

可选：如果希望直接在源码工程内实现 Fabric 专属修改，可在仓库根目录执行 `git apply --check <补丁目录>/patches/fabric-source.patch`，确认后 `git apply <补丁目录>/patches/fabric-source.patch`。此补丁只在 `fabric/build.gradle` 的 `shadowJar` 中过滤目标配置行，意在保持 Forge 不变。该构建期实现是本次新增的等效候选方案，未经 Gradle 实测，不是此前实际 FCL-v1 的制作方式。构建后务必检查合并 JAR 的 Fabric 配置确实无 `GLFWMixin`，Forge 配置仍保留它。不要同时再对已经修改的产物运行第 5 节脚本。

## 7. 验证结果与局限

本次直接比较用户原始 JAR 和实际 FCL-v1：

| 检查项 | 结果 |
| --- | --- |
| ZIP 条目数 | 两者均为 1898 |
| CRC 完整性 | 均通过 |
| 增删条目 | 无 |
| 内容变化条目 | 仅 `fabric-mtrsteamloco.mixins.json` |
| Fabric client Mixin 数量 | 23 → 22 |
| Java class / Forge / 其他资源 | 内容完全一致 |
| Python 复现与 v1 比较 | 所有 1898 个条目的内容均一致 |

原版 SHA-256：`26ac85617b7c5a58a129ba1b0c57c1a16c95e2fbd1bc9939093aa69e8d6bcd4a`

实际 FCL-v1 SHA-256：`3617f6a4a41d3df5ba3ff56c322b6d7d943d3bb4011750da9e0b79f0908bf337`

实机证据来自 `fcl-latest-3464704846417001690.log`：第 59 行列出 FCL-v1；第 753 行确认 LWJGL 3.4.1-snapshot；第 760–762 行记录 Adreno 613、MobileGlues OpenGL 4.0 上下文；第 1353 行出现另一个 `GL32C.nglDeleteSync(long)` 缺失错误（Modern UI / Arc3D）。旧的 `nglfwCreateWindow` 错误未再出现。

因此已确认窗口创建这一阻塞点被绕过，但不代表 ANTE 已完整适配 Android。尚未完成主菜单、进服、列车模型、JS 脚本、自定义轨道、装饰物件及高级渲染功能的运行验证。Modern UI 的新错误不属于此补丁的修改范围。

FCL-v1 在所有 Fabric 环境中都取消该注入，不会自动识别 Android。电脑端也会受影响；若要兼顾桌面，应另行设计条件式注入补丁，不应将其混入本版。

## 8. 回退

退出 FCL，将 FCL-v1 从 mods 移出，恢复未修改的原版 ANTE；确保 mods 内仅保留一个 ANTE 文件。原版文件及其他模组不应被本补丁覆盖。
