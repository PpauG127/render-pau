import React from 'react';
import {Composition} from 'remotion';
import {NpcFilm} from './productions/npc/Film';
import {TiedFilm} from './productions/tied/Film';
import {CastSheet} from './productions/cast/Sheet';
import {TwinsFilm} from './productions/twins/Film';
import {CastYou} from './productions/cast/You';
import {CouplesFilm} from './productions/couples/Film';
import {CouplesLongFilm} from './productions/couples2/Film';
import {WallFilm} from './productions/wall/Film';
export const Root: React.FC = () => <>
  <Composition id="NpcBlockWorld" component={NpcFilm} durationInFrames={1200} fps={30} width={1080} height={1920} defaultProps={{captions: true, audio: true}} />
  <Composition id="TiedTown" component={TiedFilm} durationInFrames={1200} fps={30} width={1080} height={1920} defaultProps={{captions: true, audio: true}} />
  <Composition id="CastSheet" component={CastSheet} durationInFrames={1} fps={30} width={1080} height={1350} />
  <Composition id="TwinTown" component={TwinsFilm} durationInFrames={1200} fps={30} width={1080} height={1920} defaultProps={{captions: true, audio: true}} />
  <Composition id="CastYou" component={CastYou} durationInFrames={1} fps={30} width={1080} height={1350} />
  <Composition id="WallLong" component={WallFilm} durationInFrames={14460} fps={30} width={1920} height={1080} defaultProps={{captions: true, audio: true}} />
  <Composition id="TwoTownsLong" component={CouplesLongFilm} durationInFrames={2850} fps={30} width={1080} height={1920} defaultProps={{captions: true, audio: true}} />
  <Composition id="TwoTowns" component={CouplesFilm} durationInFrames={1200} fps={30} width={1080} height={1920} defaultProps={{captions: true, audio: true}} />
</>;
