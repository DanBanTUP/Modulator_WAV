import numpy as np
import scipy.io.wavfile as wavfile
import argparse
import scipy
import os  # Import the 'os' module for path manipulation

def modulate_signal(input_wav, carrier_frequency):
    """
    Modulates the input WAV file using amplitude modulation (AM).

    Args:
        input_wav (str): Path to the input WAV file.
        carrier_frequency (float): Carrier frequency in Hz.

    Returns:
        numpy.ndarray: Modulated signal as a NumPy array.
    """
    try:
        sample_rate, data = wavfile.read(input_wav)
    except FileNotFoundError:
        print(f"Error: Input file '{input_wav}' not found.")
        return None

    if len(data.shape) > 1:  # Handle stereo files by averaging channels
        data = np.mean(data, axis=1)

    signal = data / np.max(np.abs(data)) # Normalize signal to [-1, 1]
    carrier = np.sin(2 * np.pi * carrier_frequency * np.arange(len(signal)) / sample_rate)
    modulated_signal = signal * carrier

    return modulated_signal


def demodulate_signal(input_wav, carrier_frequency):
    """
    Demodulates an AM-modulated WAV file.

    Args:
        input_wav (str): Path to the input WAV file (must be AM-modulated).
        carrier_frequency (float): Carrier frequency in Hz.

    Returns:
        numpy.ndarray: Demodulated signal as a NumPy array.
    """
    try:
        sample_rate, data = wavfile.read(input_wav)
    except FileNotFoundError:
        print(f"Error: Input file '{input_wav}' not found.")
        return None

    if len(data.shape) > 1:  # Handle stereo files by averaging channels
        data = np.mean(data, axis=1)

    # Low-pass filter to remove the carrier frequency (simplified approach)
    cutoff_frequency = carrier_frequency / 2 # Adjust as needed for better demodulation
    b = [1, -1]  # Simple low-pass filter coefficients
    a = [1, -0.95] # Adjust second coefficient for damping

    demodulated_signal = scipy.signal.lfilter(b, a, data)


    return demodulated_signal



def save_wav(filename, sample_rate, data):
    """Saves the audio data to a WAV file."""
    try:
        # Construct a safe output path (e.g., in the same directory as the script)
        output_path = os.path.join(".", "result.wav")  # Saves as result.wav

        wavfile.write(output_path, sample_rate, np.int16(data * 32767))  # Scale back to int16 range
    except Exception as e:
        print(f"Error saving WAV file: {e}")


def main():
    parser = argparse.ArgumentParser(description="Modulate or demodulate a WAV file.")
    parser.add_argument("mode", choices=["module", "demodule"], help="Mode of operation (module or demodule)")
    parser.add_argument("input_wav", help="Path to the input WAV file")

    args = parser.parse_args()

    carrier_frequency = 500e6  # 500 MHz in Hz

    if args.mode == "module":
        print(f"Modulating '{args.input_wav}' with carrier frequency {carrier_frequency / 1e6} MHz...")
        modulated_signal = modulate_signal(args.input_wav, carrier_frequency)
        if modulated_signal is not None:
            sample_rate, _ = wavfile.read(args.input_wav)  # Get sample rate from input file
            save_wav("result.wav", sample_rate, modulated_signal) # Save as result.wav
            print(f"Modulated signal saved to 'result.wav'")

    elif args.mode == "demodule":
        print(f"Demodulating '{args.input_wav}' with carrier frequency {carrier_frequency / 1e6} MHz...")
        demodulated_signal = demodulate_signal(args.input_wav, carrier_frequency)
        if demodulated_signal is not None:
            sample_rate, _ = wavfile.read(args.input_wav)  # Get sample rate from input file
            save_wav("result.wav", sample_rate, demodulated_signal) # Save as result.wav
            print(f"Demodulated signal saved to 'result.wav'")


if __name__ == "__main__":
    main()
