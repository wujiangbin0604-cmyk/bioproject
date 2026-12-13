// Reports written before and after the research-writing update use different heading levels.
export function splitReportSections(report: string) {
  return report.split(/^#{2,3} /m);
}
