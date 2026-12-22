import Sky from "@/components/scenery/Sky";
import Demo from "@/components/ui/Demo";
import Headline from "@/components/ui/Headline";
import Carousel from "@/components/scenery/Carousel";
import { notebookCase } from "@/components/scenery/notebook";
import a from "../../../data/runs/growth-expected_information_gain-gompertz-0.json";
import b from "../../../data/runs/growth-expected_information_gain-richards-0.json";
import c from "../../../data/runs/growth-space_filling-richards-0.json";
export default function Home() {
  return (
    <>
      <section className="hero">
        <div className="wrap">
          <p className="tag">A field notebook for simulated experiments</p>
          <h1>
            When should a<br />
            model stay silent?
          </h1>
          <p>
            Give competing growth laws a fixed budget. Follow each experiment
            and see why a confident answer can still be wrong.
          </p>
          <Demo />
        </div>
        <Sky />
      </section>
      <div className="wrap">
        <Headline />
      </div>
      <Carousel runs={[a, b, c].map(notebookCase)} />
    </>
  );
}
