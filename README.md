# Fish Audio × 飞影数字人口播

一个适用于 macOS 的 Codex Skill。给它一段文案或一条录音，它会用你在飞影中创建的数字人制作口播视频，跟进生成进度，并把成片保存到本机。

| 你提供的素材 | 声音处理 |
| --- | --- |
| 口播文案 | Fish Audio 根据参考音色合成配音 |
| 成品录音 | 保留原声和停顿，直接驱动数字人 |
| 录音和文案 | 默认用录音，文案供核对 |

## 安装

需要 macOS、Python 3 和已授权的飞影 MCP。请先在飞影创建自己的数字人。若已安装同名个人版，请先备份并保留自己的配置。

在终端运行

```sh
mkdir -p ~/.codex/skills ~/.fish-hifly
git clone https://github.com/dbmusic321/fish-hifly.git ~/.codex/skills/fish-hifly
```

在 Codex 新对话中调用 `$fish-hifly`。有多个形象时可直接指定名称，也可以把默认形象 ID 单独写在 `~/.fish-hifly/avatar.txt` 中。只用成品录音的用户到这里即可开始。

## 配置克隆配音

1. 安装 Python 依赖，运行 `python3 -m pip install --target ~/.fish-hifly/.lib msgpack`。
2. 将获授权的清晰单人录音保存为 `~/.fish-hifly/reference.wav`，把逐字对应的文字保存为 UTF-8 文件 `~/.fish-hifly/reference.txt`。
3. 在 macOS「钥匙串访问」中新建密码项目，名称填 `fish-hifly`，账户填 `api`，密码填 Fish Audio API Key。也可以在运行 Codex 的环境中设置 `FISH_AUDIO_API_KEY`。请勿将密钥写入仓库或聊天。
4. 运行 `python3 -B ~/.codex/skills/fish-hifly/scripts/audio.py check` 检查本地音频转换和逐字稿读取。此检查不会调用在线合成。

可用环境变量 `FISH_HIFLY_HOME` 自定义工作目录。更改后请将上述配置文件和依赖一并放入新目录。

## 使用示例

> $fish-hifly 用我的数字人读这句话并出片。今天的风很轻，适合慢慢走回家。

> $fish-hifly 用附件里的录音直接出片，保留我的语气和停顿。

> $fish-hifly 这次只生成配音，先让我试听。

配音保存在工作目录的「生成音频」，成片和任务编号保存在「生成视频」。中断时可提供原任务编号继续查询，避免重复提交。默认不加配乐或字幕，不自动发布。完整操作见 [SKILL.md](SKILL.md)。

## 数据与费用

克隆配音会将参考录音、逐字稿和正文发送至 Fish Audio。出片会将成品音频上传至飞影。两项服务可能分别计费，请以自己的账户和服务规则为准。仅使用有权使用的素材，保留平台标识。仓库不附带账号、密钥、音色、人物素材或成片。
