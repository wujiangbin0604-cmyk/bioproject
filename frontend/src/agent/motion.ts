// 唯一的 DNA 转速设置。1 倍对应 10 秒一圈，修改后重新构建前端。
const DNA_SPEED = 0.5;

export function helixAngle(elapsedMs: number) {
  const periodMs = 10_000 / DNA_SPEED;
  return .45 + (elapsedMs % periodMs) / periodMs * Math.PI * 2;
}
