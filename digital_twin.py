import numpy as np
import matplotlib.pyplot as plt

class FlowStateSim:
    """
    Digital Twin for Phase-Locked Flow State.
    Models the nonlinear coupling between Electrical, Thermal, and Conditioning states.
    """
    def __init__(self, dt=1e-3, T=60.0):
        self.dt = dt
        self.t = np.arange(0, T, dt)

        # System Parameters
        self.power_cap = 1.0
        self.fan_lock = True
        self.load_smoothness = 1.0  # 1.0 = Smooth LLM, 0.0 = Spiky Workload
        self.heat_capacity = 10.0
        self.cooling_coeff = 0.08
        self.coupling_strength = 0.15 # How strongly the loops interact

        # State Variables
        self.temp = 30.0
        self.phase_elec = 0.0
        self.phase_therm = 0.0
        self.coherence_metric = 0.0
        self.conditioning_state = 0.0 # "Trap memory" or "Material soak"

    def step(self):
        # 1. Electrical Oscillator (VRM/Clock)
        # Base frequency modified by conditioning state (feedback loop)
        omega_e = 2 * np.pi * (50 + 5 * self.conditioning_state)
        self.phase_elec += omega_e * self.dt

        # 2. Thermal Response Dynamics
        # Load is modulated by smoothness
        noise = (1.0 - self.load_smoothness) * np.random.normal(0, 0.5)
        load = self.power_cap + noise
        
        # Newton's Law of Cooling + Coupling Efficiency
        # If Coherence is high, effective resistance drops (Simulating Flow State efficiency)
        efficiency_gain = 0.05 * self.coherence_metric
        dissipation = (load * (1 - efficiency_gain)) - self.cooling_coeff * (self.temp - 25)
        
        self.temp += (dissipation / self.heat_capacity) * self.dt

        # 3. Thermal Oscillator (Control Loop / Heat Wave)
        # Thermal phase drifts based on Temp
        self.phase_therm += 2 * np.pi * (0.5 + 0.02 * self.temp) * self.dt

        # 4. Compute Coherence (ETPC)
        # Alignment between Electrical and Thermal Phase
        phase_diff = np.cos(self.phase_elec - self.phase_therm)
        # Low-pass filter the metric (coherence isn't instantaneous)
        self.coherence_metric = 0.95 * self.coherence_metric + 0.05 * abs(phase_diff)

        # 5. Conditioning Effect (Hysteresis)
        # Conditioning only builds if Coherence is sustained > Threshold
        if self.coherence_metric > 0.6:
            self.conditioning_state += 0.0005 # Slow build
        else:
            self.conditioning_state *= 0.999 # Slow decay

    def run(self):
        history = []
        for _ in self.t:
            self.step()
            history.append((self.temp, self.coherence_metric, self.conditioning_state))
        return np.array(history)

if __name__ == "__main__":
    print("Initializing Digital Twin...")
    sim = FlowStateSim(T=120.0) # Run for 120 seconds
    data = sim.run()
    
    print(f"Simulation Complete.")
    print(f"Final Conditioning State: {data[-1, 2]:.4f}")
    print(f"Mean Coherence: {np.mean(data[:, 1]):.4f}")
    
    # Simple ASCII Plot of Coherence
    print("\nCoherence metric over time (0s to 120s):")
    downsample = data[::2000, 1] # Sample every 2 seconds roughly
    for val in downsample:
        bar = "#" * int(val * 20)
        print(f"|{bar.ljust(20)}| {val:.2f}")
