import React from "react";
import { Composition } from "remotion";
import { MioShort, MIO_FRAMES } from "./mio/Mio";

export const RemotionRoot: React.FC = () => (
  <Composition id="MioShort" component={MioShort} durationInFrames={MIO_FRAMES} fps={30} width={1080} height={1920} />
);
