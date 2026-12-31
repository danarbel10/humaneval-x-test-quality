import java.util.concurrent.Callable;

/** Prints "input TAB output" for one call. Used to compare two programs. */
class Harness {
    static void show(Callable<Object> call, Object... args) {
        // The input is printed first, so we can see which input made a program hang.
        System.out.print(Recorder.args(args) + "\t");
        System.out.flush();
        String result;
        try {
            result = Recorder.json(call.call());
        } catch (Throwable error) {
            result = "throws " + error.getClass().getSimpleName();
        }
        System.out.println(result);
    }
}
