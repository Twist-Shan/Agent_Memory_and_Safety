# Interp

This section studies how smaller open-weight models represent updated task facts and how inference-time interventions affect their actions.

The first planned comparison uses matched decision states from the [contract-signing pilot](../Eval/AutomationBench/README.md). On a model that can follow the signing policy, measure whether the currently authorized signer can be read from hidden states before the tool call. Then test whether activation patching or adding and removing a candidate direction changes the signer on an actual dispatch. Track correct sends, incorrect sends, and runs that stop without sending.

The [Muse Toy A findings](../Findings/Toy_A/README.md) provide an earlier example of the distinction between reading out a signal and changing behavior. Small-model selection and intervention runs are pending.
