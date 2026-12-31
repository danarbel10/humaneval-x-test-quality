import java.math.BigInteger;
import java.util.*;

/** Written from the prompt only. Uses the Java library to test for primes. */
class Solution {
    public String intersection(List<Integer> interval1, List<Integer> interval2) {
        int start = Math.max(interval1.get(0), interval2.get(0));
        int end = Math.min(interval1.get(1), interval2.get(1));
        boolean prime = end > start && BigInteger.valueOf(end - start).isProbablePrime(50);
        return prime ? "YES" : "NO";
    }
}
