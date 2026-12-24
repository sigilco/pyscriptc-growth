# pyscriptc-growth

The pyscriptc adoption program: target discovery, spike queue, fence statistics, ROI metrics.

- `growth-plan.md` - the GTM strategy: phased funnel, discovery channels, launch gates.
- `spike-playbook.md` - the spike workflow: assess, queue, implement, measure, contribute.
- `project-queue.json` - the priority-ordered candidate queue (1200+ projects, consume top-down).
- `metrics/` - rolling statistics collected from spikes: fence frequency, what compiles, ROI distributions.
- `spikes/` - one directory per spiked project with the one-pager (baseline vs native, fences, next steps).

Operating rules: scores in the bulk queue are provisional until spike intake re-scores them. Consume top-down among `state=queued`. One project at a time. Metrics land here after every spike, success or failure.
