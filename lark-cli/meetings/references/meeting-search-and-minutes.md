# 视频会议与妙记参考

## `vcSearchMeetings` 参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `startTime` | string | 否 | Unix 秒级时间戳；默认最近 7 天起点 |
| `endTime` | string | 否 | Unix 秒级时间戳；默认当前时间 |
| `meetingNo` | string | 否 | 会议号精确过滤 |
| `meetingStatus` | 1/2/3 | 否 | 1=进行中，2=未开始，3=已结束（默认） |
| `pageSize` | number | 否 | 每页数量，默认 20，最大 100 |
| `pageToken` | string | 否 | 翻页 token |

示例：

```bash
feishu-cli vcSearchMeetings '{"meetingStatus":3,"pageSize":20}'
```

## `vcGetMeetingNotes` 参数

`meetingId` 与 `minuteToken` 二选一，不能同时传。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `meetingId` | string | 条件必填 | 用会议 ID 获取会议详情 |
| `minuteToken` | string | 条件必填 | 用妙记 token 获取妙记详情 |

示例：

```bash
feishu-cli vcGetMeetingNotes '{"meetingId":"6911xxxxx"}'
```

```bash
feishu-cli vcGetMeetingNotes '{"minuteToken":"obcnxxxxx"}'
```

## `minutesGetInfo`

```bash
feishu-cli minutesGetInfo '{"minuteToken":"obcnxxxxx"}'
```

## 逐字稿与媒体

```bash
feishu-cli minutesExportTranscript '{"minuteToken":"obcnxxxxx","fileFormat":"txt","needSpeaker":true,"needTimestamp":true}'
```

```bash
feishu-cli minutesDownloadMedia '{"minuteToken":"obcnxxxxx"}'
```

## 权限建议

- `vc:meeting:readonly`
- `vc:room:readonly`
- `minutes:minutes:readonly`
