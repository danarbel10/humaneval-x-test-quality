import java.util.*;

/** -20.00 to 20.00 in steps of 0.05, written with 0, 1, 2 and 3 decimals. */
class Probe {
    public static void main(String[] args) {
        for (int i = -400; i <= 400; i++) {
            String two = String.format(Locale.ROOT, "%.2f", i / 20.0);
            show(two);                                          // 14.50
            show(two + "0");                                    // 14.500
            if (i % 2 == 0) show(two.substring(0, two.length() - 1));   // 14.5
            if (i % 20 == 0) show(String.valueOf(i / 20));      // 14
        }
        show("99999.5");
        show("-99999.5");
    }

    static void show(String value) {
        Harness.show(() -> new Solution().countUpper(value), value);
    }
}
