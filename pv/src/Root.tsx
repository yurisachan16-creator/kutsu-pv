import {Composition} from 'remotion';
import {FPS, Sample, SAMPLE_FRAMES} from './Sample';
import {Chorus1, CH1_FRAMES} from './Chorus1';
import {Intro, INTRO_FRAMES} from './Intro';
import {Mygo, MYGO_FRAMES} from './Mygo';
import {MygoA, MYGO_A_FRAMES} from './MygoA';
import {Teaser, TEASER_FRAMES} from './Teaser';
import probe from './teasers/_probe.json';
import t_sh from './teasers/sh.json';
import t_sg from './teasers/sg.json';
import t_gk from './teasers/gk.json';
import t_tr from './teasers/tr.json';
import t_lt from './teasers/lt.json';
import t_fu from './teasers/fu.json';
import {Film2D, filmFrames} from './Film2D';
import film_intro from './film/intro.json';
import film_full from './film/full.json';
import film_full2 from './film/full2.json';
import film_full3 from './film/full3.json';
import film_full4 from './film/full4.json';


export const Root = () => (
  <>
    <Composition id="Film-full4" component={Film2D} width={1920} height={1080} fps={FPS} durationInFrames={filmFrames(film_full4 as any)} defaultProps={{film: film_full4 as any}} />
    <Composition id="Film-full3" component={Film2D} width={1920} height={1080} fps={FPS} durationInFrames={filmFrames(film_full3 as any)} defaultProps={{film: film_full3 as any}} />
    <Composition id="Film-full2" component={Film2D} width={1920} height={1080} fps={FPS} durationInFrames={filmFrames(film_full2 as any)} defaultProps={{film: film_full2 as any}} />
    <Composition id="Film-full" component={Film2D} width={1920} height={1080} fps={FPS} durationInFrames={filmFrames(film_full as any)} defaultProps={{film: film_full as any}} />
    <Composition id="Film-intro" component={Film2D} width={1920} height={1080} fps={FPS} durationInFrames={filmFrames(film_intro as any)} defaultProps={{film: film_intro as any}} />
    <Composition id="Teaser-sh" component={Teaser} width={1920} height={1080} fps={FPS} durationInFrames={TEASER_FRAMES} defaultProps={{spec: t_sh as any}} />
    <Composition id="Teaser-sg" component={Teaser} width={1920} height={1080} fps={FPS} durationInFrames={TEASER_FRAMES} defaultProps={{spec: t_sg as any}} />
    <Composition id="Teaser-gk" component={Teaser} width={1920} height={1080} fps={FPS} durationInFrames={TEASER_FRAMES} defaultProps={{spec: t_gk as any}} />
    <Composition id="Teaser-tr" component={Teaser} width={1920} height={1080} fps={FPS} durationInFrames={TEASER_FRAMES} defaultProps={{spec: t_tr as any}} />
    <Composition id="Teaser-lt" component={Teaser} width={1920} height={1080} fps={FPS} durationInFrames={TEASER_FRAMES} defaultProps={{spec: t_lt as any}} />
    <Composition id="Teaser-fu" component={Teaser} width={1920} height={1080} fps={FPS} durationInFrames={TEASER_FRAMES} defaultProps={{spec: t_fu as any}} />
    <Composition id="TeaserProbe" component={Teaser} width={1920} height={1080} fps={FPS} durationInFrames={TEASER_FRAMES} defaultProps={{spec: probe as any}} />
    <Composition id="MygoA" component={MygoA} width={1920} height={1080} fps={FPS} durationInFrames={MYGO_A_FRAMES} />
    <Composition id="Mygo" component={Mygo} width={1920} height={1080} fps={FPS} durationInFrames={MYGO_FRAMES} />
    <Composition id="Intro" component={Intro} width={1920} height={1080} fps={FPS} durationInFrames={INTRO_FRAMES} />
    <Composition id="Chorus1" component={Chorus1} width={1920} height={1080} fps={FPS} durationInFrames={CH1_FRAMES} />
    <Composition id="Sample" component={Sample} width={1920} height={1080} fps={FPS} durationInFrames={SAMPLE_FRAMES} />
  </>
);
