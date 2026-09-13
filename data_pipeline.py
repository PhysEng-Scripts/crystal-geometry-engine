# Lab Tools

# IMPORT LIBRARIES
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# 1. Csv reader
def csv_reader(file_path: str, delimiter: str = ",", encoding: str = "utf-8", lines_to_skip: int = 0) -> pd.DataFrame:
    '''
    INPUT: file path, delimiter, encoding, lines to skip
    FUNCTIONALITY: Load a delimited file, with validation and error handling.
    OUTPUT: DataFrame
    '''
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    if path.stat().st_size == 0:
        raise ValueError(f"File is empty: {file_path}")
    
    df = pd.read_csv(path, sep=delimiter, encoding=encoding, skiprows=lines_to_skip)
    df.columns = [col.strip() for col in df.columns]
        
    print(f"Loaded {len(df)} rows, {len(df.columns)} cols from {path.name}")
    return df


# 2. Filter
def data_filter(df: pd.DataFrame, column_name: str, min_val: float = None, max_val: float = None) -> pd.DataFrame:
    '''
    INPUT: DataFrame, column name, minimum value, maximum value
    FUNCTIONALITY: it filters the data through boolean masks and minimum/maximum values
    OUTPUT: DataFrame filtered copy (cleaned and filtered data)
    '''
    if column_name not in df.columns:
        raise KeyError(f"Column '{column_name}' not found in DataFrame.")
    
    mask = pd.Series(True, index=df.index)
    
    if min_val is not None:
        mask &= (df[column_name] >= min_val)
        
    if max_val is not None:
        mask &= (df[column_name] <= max_val)
    
    rows_dropped = len(df) - mask.sum()
    print(f"Filtered '{column_name}': {rows_dropped} anomalous rows removed.")
    return df[mask].copy()
    

# 3. Plotter
def data_plotter(x_data: pd.Series, y_data: pd.Series, x_label: str, y_label: str, title: str, plot_style: str = "scatter", width_fig: int = 10, height_fig: int = 6) -> None:
    '''
    INPUT: x and y arrays, axis labels, title, and string for plot_style ("scatter" or "line")
    FUNCTIONALITY: Renders a physically scaled, OOP-based matplotlib graph.
    OUTPUT: Displays a GUI rendering window.
    '''
    fig, ax = plt.subplots(figsize=(width_fig, height_fig))
    
    if plot_style == "scatter":
        ax.scatter(x_data, y_data, color="blue", alpha=0.7)    # alpha makes dots slightly transparent
    elif plot_style == "line":
        ax.plot(x_data, y_data, color="red", linewidth=2)
    else:
        print("Error: plot_style must be 'scatter' or 'line'")
        return # Exits the function safely if you made a typo
    
    # Apply the mathematical labels
    ax.set(xlabel=x_label, ylabel=y_label, title=title)
    
    # Turn on the grid and render the pixels
    ax.grid(True)
    plt.show()
    

### --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------









### --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# Hardware Serial Logger

# IMPORT LIBRARIES
import serial
from datetime import datetime

def serial_logger(file_name: str, port_name: str = "COM3", run_condition= lambda: True, data_queue = None, baud_rate: int = 9600):
    '''
    INPUT: The destination file_name (str), the hardware port_name (str), and the communication baud_rate (int).
    FUNCTIONALITY: Establishes a physical hardware connection, continuously listens for incoming serial bytes, decodes them, and safely logs timestamped data to a local file until interrupted by the user.
    OUTPUT: Returns the file_name string (and actively generates a physical CSV file on the hard drive).
    '''
    # 1. Open the physical hardware port
    board = serial.Serial(port_name, baud_rate)
    
    # 2. Create the safe file manager to open "lab_record.csv" in append mode
    with open(file_name, "a") as file:

        # 3. Implement the safe exit watcher
        try:

            while run_condition():
                # a. Read the raw line from the serial port
                raw_bytes = board.readline()
                # b. Decode the bytes and strip the hidden characters
                value = raw_bytes.decode('utf-8').strip()
                if data_queue is not None:
                    data_queue.put(value)
                
                # c. Get the exact current time formatted as HH:MM:SS
                current_time = datetime.now().strftime("%H:%M:%S")
                # d. Create a single string joining time and data with a comma
                csv_line = f"{current_time}, {value}\n"
                # e. Write the line to the file
                file.write(csv_line)
                # f. Force the computer to push the data to the hard drive immediately
                file.flush()
                # Optional: Print to the screen so you can see it working
                print(csv_line.strip())
        # 4. Catch the Ctrl+C keyboard interrupt        
        except KeyboardInterrupt:
            print("Data logging stopped by user.")
    # 5. Once the loop breaks, safely close the hardware port
    board.close()
    print("Serial port closed. Hardware released.")   

    return file_name


