import Count from "../motion/Count";
const figures = [
  [
    "240",
    "simulated episodes across two domains, four selectors and ten seeds",
  ],
  [
    "7 / 10",
    "held-out Richards episodes correctly abstained by query by committee",
  ],
  [
    "15 / 20",
    "growth development episodes identified by expected information gain",
  ],
  [
    "80 / 80",
    "predator-prey development episodes identified across all four selectors",
  ],
];
export default function Headline() {
  return (
    <section className="headline">
      <h2>Full benchmark</h2>
      <dl className="stats">
        {figures.map(([value, text]) => (
          <div key={text}>
            <dt>
              <Count value={value} />
            </dt>
            <dd>{text}</dd>
          </div>
        ))}
      </dl>
      <p>
        Simulated, budget 15, log-noise 0.3, threshold 0.95. Wilson intervals
        are wide at this scale, so no selector is declared the winner.
      </p>
    </section>
  );
}
