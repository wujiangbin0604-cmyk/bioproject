import { useEffect, useRef } from 'react';
import { usePreferences } from '../hooks/usePreferences';
import { createHelix } from './dnaRenderer';
import { helixAngle } from './motion';

export function ResearchHero() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const { settings: { theme } } = usePreferences();
  useEffect(() => {
    const element = canvas.current;
    if (!element?.getContext('2d')) return;
    const helix = createHelix(element, theme === 'dark');
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    let frame = 0, visible = false, elapsed = 0, last = 0;
    const draw = (now: number) => {
      if (last) elapsed += now - last;
      last = now;
      helix.draw(helixAngle(elapsed));
      frame = requestAnimationFrame(draw);
    };
    const sync = () => {
      cancelAnimationFrame(frame);
      last = 0;
      if (!document.hidden && visible && !reduced.matches) frame = requestAnimationFrame(draw);
    };
    const observer = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); });
    const resize = new ResizeObserver(() => { helix.resize(); helix.draw(helixAngle(elapsed)); });
    resize.observe(element);
    observer.observe(element);
    document.addEventListener('visibilitychange', sync);
    reduced.addEventListener('change', sync);
    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      resize.disconnect();
      document.removeEventListener('visibilitychange', sync);
      reduced.removeEventListener('change', sync);
    };
  }, [theme]);
  return <section className="agent-hero">
    <canvas ref={canvas} aria-hidden="true" />
    <div><h1>今天想研究什么？</h1><p>从一个问题开始，探索基因表达数据。</p></div>
  </section>;
}
