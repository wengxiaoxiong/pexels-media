# Pexels Media Skill

[English](./README.md)

![head.webp](./head.webp)

`pexels-media` 是一个 Codex skill，用来通过 Pexels API 搜索、查看和下载图片与视频素材。

这个 skill 适合这样的工作流：用户提供自己的 Pexels API key，然后通过结构化命令快速获取素材，而不需要手动打开 Pexels 网站查找。

## 安装方式

请使用下面的命令安装这个 skill：

```bash
npx skills add https://github.com/wengxiaoxiong/pexels-media
```

这个仓库的推荐使用方式，就是通过上面的命令作为 skill 源进行安装。

## 功能

- 按关键词搜索图片，并支持方向、尺寸、颜色、语言区域、页码和每页数量等筛选
- 获取 Pexels curated 图片集合
- 通过 ID 获取单张图片详情
- 按关键词搜索视频，并支持方向、尺寸、语言区域及时长过滤
- 获取 popular 视频列表
- 通过 ID 获取单个视频详情
- 将返回的图片或视频直链下载到本地文件
- 输出更适合 agent 和脚本消费的标准化 JSON

## 项目结构

- `SKILL.md`: skill 说明与触发场景
- `agents/openai.yaml`: skill 的 UI 元数据
- `references/api.md`: 精简版 Pexels API 参考
- `scripts/pexels_media.py`: 调用 Pexels API 的 Python CLI

## API Key

Pexels API 通过 `Authorization` header 传递 API key。

可以在这里申请 API key：`https://www.pexels.com/api/`

推荐配置方式：

```bash
export PEXELS_API_KEY="your_api_key_here"
```

也可以通过 `--api-key` 直接传入。

## 使用方式

### 搜索图片

```bash
python3 scripts/pexels_media.py search-photos --query "modern office desk" --per-page 5
```

### 搜索视频

```bash
python3 scripts/pexels_media.py search-videos --query "city timelapse" --per-page 5 --min-duration 5 --max-duration 30
```

### 通过 ID 获取图片

```bash
python3 scripts/pexels_media.py get-photo --id 2014422
```

### 通过 ID 获取视频

```bash
python3 scripts/pexels_media.py get-video --id 857195
```

### 下载素材直链

```bash
python3 scripts/pexels_media.py download-url --url "https://images.pexels.com/photos/2014422/pexels-photo-2014422.jpeg" --out ./downloads/desk.jpg
```

## 输出

默认情况下，CLI 会返回标准化 JSON，核心字段包括：

- 素材 ID
- 类型
- 宽高
- 视频时长
- 作者信息
- 预览图链接
- 直接下载链接

在支持的命令上加 `--raw` 可以返回 Pexels 原始 API payload。

## 依赖

- Python 3
- 有效的 Pexels API key

## 说明

- CLI 仅依赖 Python 标准库。
- 未提供 API key 时，脚本会直接报错并退出。
- 当前实现遵循 Pexels 官方 API 文档中已接入的接口。
