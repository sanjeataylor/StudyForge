
#include <iostream>
#include <string>
#include <iomanip>
using namespace std;

int main(int argc, char* argv[]) {
    if (argc < 2) {
        cout << "Missing calculation type";
        return 1;
    }

    string action = argv[1];

    if (action == "score" && argc == 4) {
        int correct = stoi(argv[2]);
        int total = stoi(argv[3]);

        double percentage = 0;

        if (total > 0) {
            percentage = (double)correct / total * 100;
        }

        cout << fixed << setprecision(1) << percentage;
    }
    else if (action == "priority" && argc == 4) {
        int wrong = stoi(argv[2]);
        int attempts = stoi(argv[3]);

        int priority = wrong * 10 + attempts * 2;

        if (priority > 100) {
            priority = 100;
        }

        cout << priority;
    }
    else {
        cout << "Invalid calculation";
        return 1;
    }

    return 0;
}
