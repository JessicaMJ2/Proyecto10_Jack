import os
import sys

def main():
    if len(sys.argv) != 2:
        print("Usage: python JackAnalyzer.py <input.jack or directory>")
        sys.exit(1)

    input_path = sys.argv[1]

    from JackTokenizer import JackTokenizer
    from CompilationEngine import CompilationEngine

    jack_files = []
    success_count = 0
    error_count = 0

    if os.path.isfile(input_path) and input_path.endswith('.jack'):
        jack_files.append(input_path)
    elif os.path.isdir(input_path):
        for file in os.listdir(input_path):
            if file.endswith('.jack'):
                jack_files.append(os.path.join(input_path, file))
    else:
        print("Error: Input must be a .jack file or directory containing .jack files")
        sys.exit(1)

    if not jack_files:
        print("Error: No .jack files found")
        sys.exit(1)

    for jack_file in jack_files:
        print(f"Processing: {jack_file}")

        base_name = jack_file.replace('.jack', '')
        xml_file = base_name + '.xml'

        try:
            tokenizer = JackTokenizer(jack_file)
            compiler = CompilationEngine(tokenizer, xml_file)
            compiler.compileClass()
            print(f"Generated: {xml_file}")
            success_count += 1
        except Exception as e:
            print(f"Error processing {jack_file}: {e}")
            error_count += 1

    # Mensaje final más informativo
    if error_count == 0:
        print(f"Analysis completed successfully! Processed {success_count} file(s).")
    else:
        print(f"Analysis completed with {error_count} error(s). Processed {success_count} file(s) successfully.")

if __name__ == "__main__":
    main()