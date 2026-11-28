# 平台密码学适配：密钥来源、签名能力与身份核验

这里记录已观察的历史实现机制及复核方法，不是当前版本兼容性承诺。安装包内的格式常量与设备上受访问控制的密钥是不同的对象；不要把应用自己的配置 `KeyStore` 和操作系统的 `AndroidKeyStore` / Keychain 混淆。

## AES：优先从对应安装包调查

历史 TapTap 国服和 Google Play 国际版均存在由安装包内代码重建的保存密钥配置，使用各自的 `SAVE_DATA_KEY`（32 字节），国服与国际版的值不同。历史 Android 与 iOS 国际版的 AES 保存密钥经过独立 SHA-256 比较一致，支持两端使用同一套 AES 密钥字节的结论；不公布实际密钥或指纹，也不得从渠道名称推断新版本相同。历史真实明文解析与原 IV 再加密的密文回环支持内置 AES 密钥这一结论。**系统 RSA 的动态生成不意味着 AES 也按设备随机生成。** 如果当前版本改用动态 AES，须用新证据确认。

对于自己合法取得的对应版本安装包，静态调查从 Unity IL2CPP 的元数据 `global-metadata.dat` 与对应原生二进制开始（Android ELF / iOS Mach-O）。不要只搜索可读字符串：历史配置由反射方法构造字节，后经 BSON 反序列化。沿玩家保存器的真实构造调用追踪，而非遍历所有资源或购买相关密钥。

历史符号线索（名称可能变化）：

- `ApplicationContext._Init` → `KeyStoreFactory.Create` → `IKeyStoreExtension.Init`；确认实际传给 `PlayerRecordSaver` 的配置项为 `SAVE_DATA`。
- 配置构造通过反射调用树将字节写入内存缓冲区；依据当前版本的控制流、写入索引及有效 BSON 长度验证配置重建是否完整，而不是复用旧地址、节点数或缓冲区大小。
- `SAVE_DATA_KEY` 是候选 AES 材料；`FallbackCryptoEncryptor` → `CryptoEncryptor` 是历史玩家保存链，不能将普通 `AesEncryptor` 或其他用途的配置项误认为主档路径。
- 检查真实正常样本的分帧、AES-256-CBC、PKCS#7、完整 BSON 边界及原 IV 下的密文逐字节回环；用错误 AES 参数做负对照。仅填充正确不算成功，原 IV 回环只用于验证原样本，新的加密应使用合适的新 IV。

各渠道分别验证。若安装包内的候选不能解释真实样本，回到保存器调用链调查格式变更、密钥派生或系统密钥接口；不要用历史密钥值、猜测值或其他用途的秘密补齐。

## Android：本地 RSA 是系统签名服务

历史 DEX 中可定位 `com.rayark.keystoretool.KeyStoreSignature`、`RsaKeyManagement` 及 `Utilities`，由 JNI 调用连接 `SystemKeyCrypto`。Java 侧使用 `KeyStore.getInstance("AndroidKeyStore")`，按别名查询或生成 RSA 密钥对；签名使用私钥与 `SHA1withRSA`，验签使用证书公钥。历史 legacy 与 current 路径的别名规则可能不同，不能推定两者引用同一密钥。应从当前保存调用链确认使用的分支与目标应用身份。AndroidKeyStore 是应用身份隔离的系统服务，不是 APK 内的 AES 配置。Root、设备完整性证明或 APK 签名证书不能替代对存档公钥及目标签名能力的验证。

设计适配器时优先使用目标应用已有的正常保存或经授权的签名能力。不能假定系统密钥可导出；不要清空 Keystore、重新生成替代密钥或以源端签名冒充目标签名。取得可信目标公钥后，先独立验证未修改的目标基线，再判断候选签名是否匹配。

## iOS：Keychain 密钥及设备备份的关系

历史原生实现通过 `SecItemCopyMatching` 查询 RSA 密钥，缺失时 `SecKeyGeneratePair` 创建持久密钥；查询条件包括 `kSecClassKey`、`kSecAttrApplicationTag`、`kSecAttrKeyTypeRSA`、密钥类别及引用返回。应用标签由标识符与后缀构成，不能据 Bundle ID 猜测完整标签。`kSecAttrIsPermanent` 表明其设计为持久化；签名身份、Keychain access group、保护类及实际 entitlement 共同决定能否访问。相同 Bundle ID、不同签名安装方式不保证共享密钥。Legacy/Current 两种格式曾均调用 `IOSKeychainSignature`，不是免验签路径。

历史签名代码使用 `CC_SHA1` 生成摘要后调用 `SecKeyRawSign`（`kSecPaddingPKCS1SHA1`），对应 RSA-2048 / PKCS#1 v1.5 / SHA-1。正常保存可以使用目标自身的密钥完成签名。

另一条已研究的能力来源是**用户自己的加密设备备份**：普通软件 RSA 的持久记录可能随可迁移 Keychain 条目进入加密备份，不能将其概括为所有 Keychain 密钥均可恢复。需要分别考虑备份文件层解密、Keychain 记录保护层、备份保护类以及硬件绑定或不可迁移项目。`Manifest.plist` / BackupKeyBag、`KeychainDomain/keychain-backup.plist` 是相关格式的调查入口；`keys` 类中保存密钥属性与保护后的数据。备份存在或能打开不等于对应签名能力可用。优先在用户可信本地使用其已有合法备份处理能力，仅限目标应用相关条目，不扫描或导出其他账号凭证，不将备份、密码或密钥交给远程 Agent。

研究备份兼容性时，可参考 Apple 开源 [Security](https://github.com/apple-oss-distributions/Security) 与 [iOS Backup Explorer](https://github.com/slammingprogramming/iOS-backup-explorer) 的备份解析实现。历史软件密钥备份记录涉及 Keybag 保护类、AES key wrap 和认证加密；不能假设备份容器与每条记录使用同一密钥或格式。可用的目标 RSA 对象应由本地适配器提供，不将设备备份解析器或其他凭证处理混入游戏迁移工具。

识别目标签名身份不必预先知道公钥指纹：若已有合法可用的候选 RSA 签名能力，可取得其对应公钥，直接验证**未修改的目标原档**的现有签名。通过该验证才建立候选与基线的关联；没有匹配则仍为未知或不可用。原档通常不携带 SPKI 公钥。此方法同样适用于 Android；不能用候选密钥自己签署的挑战作为唯一身份依据。

## 签名接口与封装契约

对于经独立验证符合旧格式的目标基线，消息为 `IV || ciphertext`，不是明文 BSON，也不含四字节头或末尾签名。签名算法为 RSA-2048 / PKCS#1 v1.5 / SHA-1；使用消息型接口时直接传入完整消息，使用明确支持预哈希的接口时传入一次 SHA-1 的摘要，避免重复哈希。输出应为 256 字节；同一消息和同一密钥在 PKCS#1 v1.5 下应产生一致的签名。更改 IV 或密文后须重新计算消息，不沿用原签名。具体字节契约见 [容器参考](container-integrity.md)。

离线签名与应用内自主保存都需要目标可用的正确签名能力。独立公钥验签、错误公钥及修改消息负对照只是密码学验收；应用是否接受还须由目标接收契约及正常加载、自主保存、再次启动确认。当前公共包仅提供公钥验签，没有密钥提取器、签名执行器或加解密执行器。上述是可用于独立实现适配器的历史技术线索，不代表工具已经实现。
