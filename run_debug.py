import traceback
try:
    import run_and_measure
    run_and_measure.main()
except Exception as e:
    traceback.print_exc()
