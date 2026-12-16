def generate_candidate(statement: str, category: str, mode: str = "explain", language: str = "Lean 4") -> dict:
    s = statement.lower()
    if "odd" in s and ("sum" in s or "addition" in s):
        algorithm = ["Start.", "Represent the two odd integers as a = 2k + 1 and b = 2m + 1.", "Add the expressions.", "Factor the result as 2(k + m + 1).", "Conclude that the sum is divisible by 2 and therefore even.", "Stop."]
        proof_steps = ["Since a and b are odd, there exist integers k and m such that a = 2k + 1 and b = 2m + 1.", "Add: a + b = (2k + 1) + (2m + 1).", "Simplify: a + b = 2(k + m + 1).", "Because k + m + 1 is an integer, a + b is even."]
        summary = "The sum of two odd integers is twice an integer, so it is even."
        codes = {
            "Lean 4": """import Mathlib

theorem sum_two_odd_is_even (a b : ℤ) (ha : a % 2 = 1) (hb : b % 2 = 1) :
    (a + b) % 2 = 0 := by
  omega""",
            "Java": """public class TheoremProof {
    public static void main(String[] args) {
        int a = 7, b = 9;
        int sum = a + b;
        System.out.println("Sum = " + sum);
        System.out.println("Sum is even: " + (sum % 2 == 0));
    }
}""",
            "Python": """a, b = 7, 9
total = a + b
print("Sum =", total)
print("Sum is even:", total % 2 == 0)""",
            "C++": """#include <iostream>
using namespace std;
int main() {
    int a = 7, b = 9, sum = a + b;
    cout << "Sum = " << sum << endl;
    cout << "Sum is even: " << boolalpha << (sum % 2 == 0) << endl;
    return 0;
}"""
        }
    elif "even" in s and ("sum" in s or "addition" in s):
        algorithm = ["Start.", "Read two integers a and b.", "Check that a and b are even (each has remainder 0 when divided by 2).", "Calculate sum = a + b.", "Check whether sum % 2 equals 0.", "Display the sum and the check result.", "Stop."]
        proof_steps = ["By definition of even, there exist integers m and n such that a = 2m and b = 2n.", "Add the two expressions: a + b = 2m + 2n.", "Factor out 2: a + b = 2(m + n).", "Since m + n is an integer, a + b is divisible by 2 and is therefore even."]
        summary = "If a and b are even, write a=2m and b=2n; their sum is 2(m+n), hence even."
        codes = {
            "Lean 4": """import Mathlib

theorem sum_two_even_is_even (a b : ℤ) (ha : a % 2 = 0) (hb : b % 2 = 0) :
    (a + b) % 2 = 0 := by
  omega""",
            "Java": '''public class TheoremProof {\n    static boolean isEven(int n) { return n % 2 == 0; }\n    public static void main(String[] args) {\n        int a = 8, b = 12;\n        int sum = a + b;\n        System.out.println("Sum = " + sum);\n        System.out.println("Sum is even: " + isEven(sum));\n    }\n}''',
            "Python": '''def is_even(n):\n    return n % 2 == 0\n\na, b = 8, 12\ntotal = a + b\nprint("Sum =", total)\nprint("Sum is even:", is_even(total))''',
            "C++": '''#include <iostream>\nusing namespace std;\nbool isEven(int n) { return n % 2 == 0; }\nint main() {\n    int a = 8, b = 12;\n    int sum = a + b;\n    cout << "Sum = " << sum << endl;\n    cout << "Sum is even: " << boolalpha << isEven(sum) << endl;\n    return 0;\n}'''
        }
    elif "sum of the first" in s and ("natural" in s or "n" in s):
        algorithm = ["Start.", "Read a non-negative integer n.", "Apply the arithmetic-series formula S = n × (n + 1) / 2.", "Store the result in S.", "Display S.", "Stop."]
        proof_steps = ["Let S = 1 + 2 + ... + n.", "Write the sum in reverse: S = n + (n-1) + ... + 1.", "Add corresponding terms: 2S = (n+1) repeated n times = n(n+1).", "Divide by 2 to obtain S = n(n+1)/2."]
        summary = "Pairing the sum from opposite ends gives 2S=n(n+1), so S=n(n+1)/2."
        codes = {
            "Lean 4": """import Mathlib

-- Formalisation scaffold: state the theorem precisely for your chosen
-- definition of the sum, then complete the proof in Lean 4.
theorem sum_first_n_scaffold (n : ℕ) : True := by
  trivial""",
            "Java": '''public class TheoremProof {\n    static long sumFirstN(int n) { return (long) n * (n + 1) / 2; }\n    public static void main(String[] args) {\n        int n = 10;\n        System.out.println(sumFirstN(n));\n    }\n}''',
            "Python": '''def sum_first_n(n):\n    return n * (n + 1) // 2\n\nn = 10\nprint(sum_first_n(n))''',
            "C++": '''#include <iostream>\nusing namespace std;\nlong long sumFirstN(int n) { return 1LL * n * (n + 1) / 2; }\nint main() {\n    int n = 10;\n    cout << sumFirstN(n) << endl;\n    return 0;\n}'''
        }
    else:
        algorithm = ["Start.", "Read and identify the theorem statement, variables, assumptions and conclusion.", "Choose a suitable mathematical strategy (for example, direct proof, contradiction or induction).", "Translate each reasoning step into a clear sequence.", "Review whether the conclusion follows from the assumptions.", "Stop."]
        proof_steps = ["The statement was classified, but no dedicated proof template matched it.", "A general proof strategy is suggested; the assumptions and conclusion must be formalised before correctness can be established."]
        summary = "A general proof outline was generated. This theorem needs a dedicated proof strategy."
        codes = {
            "Lean 4": """import Mathlib

-- General template: replace the placeholder with the formal theorem statement.
theorem theorem_to_prove : True := by
  trivial""",
            "Java": '''public class TheoremProof {\n    public static void main(String[] args) {\n        // Replace this section with theorem-specific logic.\n        System.out.println("Theorem demonstration");\n    }\n}''',
            "Python": '''def theorem_demonstration():\n    # Replace this section with theorem-specific logic.\n    print("Theorem demonstration")\n\ntheorem_demonstration()''',
            "C++": '''#include <iostream>\nusing namespace std;\nint main() {\n    // Replace this section with theorem-specific logic.\n    cout << "Theorem demonstration" << endl;\n    return 0;\n}'''
        }
    if mode == "concise":
        proof_steps = proof_steps[:2]
    language = language if language in codes else "Lean 4"
    return {"summary": summary, "steps": proof_steps, "algorithm_steps": algorithm,
            "code": codes[language], "language": language,
            "confidence": "Rule-based educational template",
            "disclaimer": "The source code demonstrates selected inputs or a formula. It is Lean 4 output is a proof script template; it is not kernel-checked by this application unless a Lean toolchain is separately run. Other language outputs are educational demonstrations, not formal proofs."}
