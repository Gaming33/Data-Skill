# 视频会议与妙记索引

## 工具总览

- `vcSearchMeetings`：搜索历史会议记录
- `vcGetMeetingNotes`：通过 `meetingId` 或 `minuteToken` 获取会议/妙记详情
- `minutesGetInfo`：获取妙记基础信息
- `minutesExportTranscript`：导出妙记逐字稿（txt/srt）
- `minutesDownloadMedia`：下载妙记音视频到本地

## 推荐调用顺序

1. `vcSearchMeetings` 找到目标会议（拿 `meetingId`）
2. `vcGetMeetingNotes` 获取会议详情或关联妙记信息
3. 有 `minuteToken` 后按需调用：
4. `minutesGetInfo` 看元信息
5. `minutesExportTranscript` 导出纪要文字
6. `minutesDownloadMedia` 下载音视频

## 三级文档

- `references/meeting-search-and-minutes.md`
