import numpy as np

# A sparse network of discrete-time LIF neurons, simulated two ways:
# clock-driven (visit every synapse every step) and event-driven (visit only
# the fan-out of neurons that spiked). Both must give identical spikes.
N, FAN_OUT, STEPS = 1000, 100, 1000          # 1000 neurons, 100 targets each, 1000 steps of 1 ms
BETA, THRESHOLD, W_SYN = 0.9, 1.0, 0.005
rng = np.random.default_rng(7)
targets = np.array([rng.choice(N, FAN_OUT, replace=False) for _ in range(N)])
weights = np.full((N, FAN_OUT), W_SYN)
drive_noise = rng.random((STEPS, N))


def external_drive(step, p_ext):
    return 1.0 * (drive_noise[step] < p_ext)          # an external kick big enough to fire


def run_clock_driven(p_ext):
    u = np.zeros(N)
    spikes = np.zeros(N, dtype=bool)
    syn_ops = neuron_updates = 0
    record = []
    for step in range(STEPS):
        active = spikes.astype(float)
        incoming = np.bincount(targets.ravel(), (weights * active[:, None]).ravel(), N)
        syn_ops += N * FAN_OUT                     # every synapse is read every step
        u = BETA * u + incoming + external_drive(step, p_ext)
        neuron_updates += N
        spikes = u >= THRESHOLD
        u[spikes] = 0.0
        record.append(np.flatnonzero(spikes))
    return record, syn_ops, neuron_updates


def run_event_driven(p_ext):
    u = np.zeros(N)
    spikes = np.zeros(N, dtype=bool)
    syn_ops = neuron_updates = 0
    record = []
    for step in range(STEPS):
        fired = np.flatnonzero(spikes)             # only the fan-out of spiking neurons
        incoming = np.bincount(targets[fired].ravel(), weights[fired].ravel(), N)
        syn_ops += len(fired) * FAN_OUT
        u = BETA * u + incoming + external_drive(step, p_ext)
        neuron_updates += N
        spikes = u >= THRESHOLD
        u[spikes] = 0.0
        record.append(np.flatnonzero(spikes))
    return record, syn_ops, neuron_updates


print("Part 1: same network, two simulation strategies (external kick probability 0.005 per step)")
rec_c, ops_c, upd_c = run_clock_driven(0.005)
rec_e, ops_e, upd_e = run_event_driven(0.005)
identical = all(np.array_equal(a, b) for a, b in zip(rec_c, rec_e))
total_spikes = sum(len(r) for r in rec_e)
rate_hz = total_spikes / N / (STEPS / 1000.0)
print(f"  identical spike trains: {identical}")
print(f"  total spikes {total_spikes}, mean rate {rate_hz:.2f} Hz per neuron")
print(f"  spikes on the last step (never delivered inside the window): {len(rec_e[-1])}")
print(f"  clock-driven: synaptic ops {ops_c:,}, neuron updates {upd_c:,}")
print(f"  event-driven: synaptic ops {ops_e:,}, neuron updates {upd_e:,}")
print(f"  event-driven synaptic work is {ops_e / ops_c:.4f} of clock-driven ({ops_c / ops_e:.1f}x fewer)")

# Part 2: back-of-envelope energy with ASSUMED costs in arbitrary units (not chip data).
E_EVENT, E_DENSE, E_NEURON = 10.0, 1.0, 2.0
print("\nPart 2: assumed costs: event-driven synaptic op 10 units, dense clocked synaptic op 1 unit,")
print("        neuron update 2 units in both designs (illustrative numbers, not measurements)")
print("  p_ext | rate Hz | spikes/step | event ops | dense ops | event energy | dense energy | event/dense")
for p_ext in [0.001, 0.005, 0.02, 0.1, 0.2]:
    rec, ops, upd = run_event_driven(p_ext)
    spikes = sum(len(r) for r in rec)
    hz = spikes / N / (STEPS / 1000.0)
    dense_ops = N * FAN_OUT * STEPS
    e_event = E_EVENT * ops + E_NEURON * upd
    e_dense = E_DENSE * dense_ops + E_NEURON * upd
    print(f"  {p_ext:5.3f} | {hz:7.2f} | {spikes / STEPS:11.1f} | {ops:9,} | {dense_ops:9,} | "
          f"{e_event:12,.0f} | {e_dense:12,.0f} | {e_event / e_dense:11.3f}")

# Part 3: break-even firing probability per step for synaptic energy alone.
p_star = E_DENSE / E_EVENT
print(f"\nPart 3: synaptic break-even spike probability per step = {E_DENSE:.0f}/{E_EVENT:.0f} = {p_star:.2f}"
      f" -> {p_star * 1000:.0f} Hz at 1 ms steps")
